"""Private, byte-preserving script storage for Linux."""

import fcntl
import os
import shutil
import stat
import unicodedata
import uuid
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from .content import validate_shell

_RESERVED = {"add", "list", "read", "update", "remove"}


def normalize(name: str) -> str:
    name = unicodedata.normalize("NFC", name)
    if (
        not name
        or name != name.strip()
        or name.startswith("-")
        or name in _RESERVED
        or name in {".", ".."}
        or any(c in "/\\" or unicodedata.category(c) in {"Cc", "Cs", "Zl", "Zp"}
               for c in name)
    ):
        raise ValueError("invalid or reserved script name")
    return name


def _data_home() -> tuple[Path, int]:
    """Return the data path and the number of HOME components allowed to follow links."""
    data = Path(os.environ.get("XDG_DATA_HOME", ""))
    if data.is_absolute():
        return data, 0
    home = Path(os.environ.get("HOME", ""))
    if not home.is_absolute():
        raise OSError("set an absolute HOME or XDG_DATA_HOME")
    return home / ".local/share", len(home.parts)


@contextmanager
def _library(*, create=False):
    base, home_parts = _data_home()
    if ".." in base.parts:
        raise OSError("parent traversal in data path")
    # Anchor each lookup to the directory already opened, even during renames.
    with ExitStack() as stack:
        parent = None
        for index, part in enumerate(base.parts):
            if create and index:
                _mkdir(parent, part)
            flags = os.O_DIRECTORY | os.O_PATH
            if index >= home_parts:
                flags |= os.O_NOFOLLOW
            parent = os.open(part, flags, dir_fd=parent)
            stack.callback(os.close, parent)
        root = _private(stack, parent, "rices", create)
        try:
            anchor = _private(stack, root, "scripts")
        except FileNotFoundError:
            try:
                os.stat("shell", dir_fd=root, follow_symlinks=False)
            except FileNotFoundError:
                if not create:
                    raise
                _mkdir(root, "scripts")
            # A concurrent first writer may have created both directories.
            try:
                anchor = _private(stack, root, "scripts")
            except FileNotFoundError as error:
                raise OSError("shell/ without scripts/; inspect the library") from error
        yield root, anchor


def _mkdir(parent, name):
    try:
        os.mkdir(name, 0o700, dir_fd=parent)
    except FileExistsError:
        pass


def _private(stack, parent, name, create=False):
    if create:
        _mkdir(parent, name)
    directory = os.open(name, os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    stack.callback(os.close, directory)
    info = os.fstat(directory)
    if info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise OSError("expected private directories owned by you (0700)")
    return directory


def _directories(stack, root, anchor, *, create_shell=False):
    """Resolve the sibling afresh under the common lock."""
    directories = {"exec": anchor}
    try:
        directories["shell"] = _private(stack, root, "shell", create_shell)
    except FileNotFoundError as error:
        if create_shell:
            raise OSError("storage directory changed") from error
    return directories


def _conflict(name):
    return OSError(f"conflicting entries for {name!r}; inspect scripts/ and shell/")


def _lookup(directories, name):
    found = None
    for mode, directory in directories.items():
        try:
            info = os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            continue
        if found:
            raise _conflict(name)
        found = mode, info
    return found


def _registered(info: os.stat_result) -> bool:
    return (
        stat.S_ISREG(info.st_mode)
        and info.st_nlink == 1
        and info.st_uid == os.geteuid()
        and stat.S_IMODE(info.st_mode) == 0o600
    )


@contextmanager
def _regular(path, *, directory=None):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY
    with os.fdopen(os.open(path, flags, dir_fd=directory), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise OSError("expected a regular file")
        if directory is not None and not _registered(info):
            raise OSError("unsafe stored file")
        yield stream


@contextmanager
def _locked(directory, mode=fcntl.LOCK_EX):
    # Cooperating processes lock the directory inode without a separate lock file.
    fcntl.flock(directory, mode)
    try:
        yield
    finally:
        fcntl.flock(directory, fcntl.LOCK_UN)


@contextmanager
def _prepared_copy(original, directory, mode):
    fd = os.open(".", os.O_TMPFILE | os.O_RDWR, 0o600, dir_fd=directory)
    with os.fdopen(fd, "w+b") as copy:
        os.fchmod(fd, 0o600)
        shutil.copyfileobj(original, copy)
        copy.flush()
        if mode == "shell":
            copy.seek(0)
            validate_shell(copy)
        os.fsync(fd)
        yield fd


def _link_copy(fd: int, name: str, directory: int) -> None:
    try:
        os.link(f"/proc/self/fd/{fd}", name, dst_dir_fd=directory)
    except FileNotFoundError as error:
        raise OSError("cannot publish copy via /proc/self/fd") from error


def add(name: str, source: str, *, shell=False) -> None:
    name = normalize(name)
    mode = "shell" if shell else "exec"
    with _regular(source) as original, _library(create=True) as (root, anchor), ExitStack() as stack:
        with _locked(anchor):
            directory = _directories(stack, root, anchor, create_shell=shell)[mode]
        with _prepared_copy(original, directory, mode) as fd, _locked(anchor):
            current = _directories(stack, root, anchor)
            if _lookup(current, name):
                raise FileExistsError(name)
            if mode not in current or not os.path.sameopenfile(directory, current[mode]):
                raise OSError("storage directory changed")
            _link_copy(fd, name, directory)


@dataclass(frozen=True)
class Selection:
    name: str
    mode: str
    script: BinaryIO
    version: os.stat_result
    root: int
    anchor: int
    directory: int


@contextmanager
def select(name: str):
    """Keep the chosen inode alive without holding the lock during use."""
    name = normalize(name)
    with _library() as (root, anchor), ExitStack() as stack:
        with _locked(anchor, fcntl.LOCK_SH):
            directories = _directories(stack, root, anchor)
            found = _lookup(directories, name)
            if not found:
                raise FileNotFoundError(name)
            mode, _ = found
            directory = directories[mode]
            script = stack.enter_context(_regular(name, directory=directory))
            version = os.fstat(script.fileno())
        yield Selection(name, mode, script, version, root, anchor, directory)


@contextmanager
def _current(selected):
    with _locked(selected.anchor), ExitStack() as stack:
        directories = _directories(stack, selected.root, selected.anchor)
        found = _lookup(directories, selected.name)
        if not found or found[0] != selected.mode:
            raise OSError("stored script changed or disappeared")
        _, info = found
        if (not _registered(info) or not os.path.samestat(info, selected.version)
                or info.st_ctime_ns != selected.version.st_ctime_ns):
            raise OSError("stored script changed or disappeared")
        yield directories[selected.mode]


def update(name: str, source: str) -> None:
    with select(name) as selected, ExitStack() as stack:
        name = selected.name
        try:
            original = stack.enter_context(_regular(source))
        except FileNotFoundError as error:
            raise OSError("source file not found") from error
        with (
            _prepared_copy(original, selected.directory, selected.mode) as fd,
            _current(selected) as directory,
        ):
            # Leading hyphens are invalid registration names.
            pending = f"-update-{uuid.uuid4().hex}"
            try:
                _link_copy(fd, pending, directory)
                os.replace(pending, name, src_dir_fd=directory, dst_dir_fd=directory)
            except BaseException:
                try:
                    entry = os.stat(pending, dir_fd=directory, follow_symlinks=False)
                    if os.path.samestat(entry, os.fstat(fd)):
                        os.unlink(pending, dir_fd=directory)
                except OSError:
                    pass  # Preserve the publication error if cleanup fails.
                raise


@contextmanager
def select_for_removal(name: str):
    with select(name) as selected:
        def remove():
            with _current(selected) as directory:
                os.unlink(selected.name, dir_fd=directory)

        yield selected, remove


def entries() -> list[tuple[str, str]]:
    result = {}
    try:
        with _library() as (root, anchor), _locked(anchor, fcntl.LOCK_SH), ExitStack() as stack:
            for mode, directory in _directories(stack, root, anchor).items():
                for entry in os.listdir(directory):
                    try:
                        if normalize(entry) != entry:
                            continue
                        info = os.stat(entry, dir_fd=directory, follow_symlinks=False)
                    except (ValueError, FileNotFoundError):
                        continue
                    if _registered(info):
                        if entry in result:
                            raise _conflict(entry)
                        result[entry] = mode
    except FileNotFoundError:
        return []
    return sorted(result.items())


def names() -> list[str]:
    return [name for name, mode in entries()]


@contextmanager
def open_script(name: str):
    with select(name) as selected:
        yield selected.script


def read(name: str, output: BinaryIO) -> None:
    with open_script(name) as script:
        shutil.copyfileobj(script, output)
