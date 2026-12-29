"""Private, byte-preserving script storage for Linux."""

import fcntl
import os
import shutil
import stat
import unicodedata
import uuid
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import BinaryIO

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
        for index, part in enumerate((*base.parts, "rices", "scripts")):
            private = index >= len(base.parts)
            if create and index:
                try:
                    os.mkdir(part, 0o700, dir_fd=parent)
                except FileExistsError:
                    pass
            flags = os.O_DIRECTORY
            if index >= home_parts:
                flags |= os.O_NOFOLLOW
            if not private:
                flags |= os.O_PATH
            parent = os.open(part, flags, dir_fd=parent)
            stack.callback(os.close, parent)
            if private:
                info = os.fstat(parent)
                if info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) != 0o700:
                    raise OSError("expected private directories owned by you (0700)")
        yield parent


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
def _prepared_copy(original, directory):
    fd = os.open(".", os.O_TMPFILE | os.O_WRONLY, 0o600, dir_fd=directory)
    with os.fdopen(fd, "wb") as copy:
        os.fchmod(fd, 0o600)
        shutil.copyfileobj(original, copy)
        copy.flush()
        os.fsync(fd)
        yield fd


def add(name: str, source: str) -> None:
    name = normalize(name)
    with _regular(source) as original, _library(create=True) as directory:
        with _prepared_copy(original, directory) as fd, _locked(directory):
            os.link(f"/proc/self/fd/{fd}", name, dst_dir_fd=directory)


@contextmanager
def _selection(name):
    with _library() as directory, ExitStack() as stack:
        with _locked(directory, fcntl.LOCK_SH):
            script = stack.enter_context(_regular(name, directory=directory))
            version = os.fstat(script.fileno())
        # Keep the inode alive so it cannot be reused while checking the selection.
        yield directory, script, version


def _require_current(directory, name, version):
    message = "stored script changed or disappeared"
    try:
        current = os.stat(name, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError as error:
        raise OSError(message) from error
    if not _registered(current) or (
        current.st_dev, current.st_ino, current.st_ctime_ns
    ) != (version.st_dev, version.st_ino, version.st_ctime_ns):
        raise OSError(message)


def update(name: str, source: str) -> None:
    name = normalize(name)
    with _selection(name) as (directory, _, version), ExitStack() as stack:
        try:
            original = stack.enter_context(_regular(source))
        except FileNotFoundError as error:
            raise OSError("source file not found") from error
        with _prepared_copy(original, directory) as fd, _locked(directory):
            _require_current(directory, name, version)
            # Leading hyphens are invalid registration names.
            pending = f"-update-{uuid.uuid4().hex}"
            try:
                os.link(f"/proc/self/fd/{fd}", pending, dst_dir_fd=directory)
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
    name = normalize(name)
    with _selection(name) as (directory, _, version):
        def remove():
            with _locked(directory):
                _require_current(directory, name, version)
                os.unlink(name, dir_fd=directory)

        yield name, remove


def names() -> list[str]:
    result = []
    try:
        with _library() as directory, _locked(directory, fcntl.LOCK_SH):
            for entry in os.listdir(directory):
                try:
                    if normalize(entry) != entry:
                        continue
                    info = os.stat(entry, dir_fd=directory, follow_symlinks=False)
                except (ValueError, FileNotFoundError):
                    continue
                if _registered(info):
                    result.append(entry)
    except FileNotFoundError:
        return []
    return sorted(result)


@contextmanager
def open_script(name: str):
    name = normalize(name)
    with _selection(name) as (_, script, _):
        yield script


def read(name: str, output: BinaryIO) -> None:
    with open_script(name) as script:
        shutil.copyfileobj(script, output)
