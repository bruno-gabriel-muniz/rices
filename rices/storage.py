"""Private, byte-preserving script storage for Linux."""

import os
import shutil
import stat
import unicodedata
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


def add(name: str, source: str) -> None:
    name = normalize(name)
    with _regular(source) as original, _library(create=True) as directory:
        # No directory entry exists until link succeeds. Closing discards failures.
        fd = os.open(".", os.O_TMPFILE | os.O_WRONLY, 0o600, dir_fd=directory)
        with os.fdopen(fd, "wb") as copy:
            os.fchmod(fd, 0o600)
            shutil.copyfileobj(original, copy)
            copy.flush()
            os.fsync(fd)
            os.link(f"/proc/self/fd/{fd}", name, dst_dir_fd=directory)


def names() -> list[str]:
    result = []
    try:
        with _library() as directory:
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
    with _library() as directory, _regular(name, directory=directory) as script:
        yield script


def read(name: str, output: BinaryIO) -> None:
    with open_script(name) as script:
        shutil.copyfileobj(script, output)
