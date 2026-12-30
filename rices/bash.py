"""Private Bash v1 dispatch. Only a successful producer commits a delivery."""

import fcntl
import os
import stat
from pathlib import Path
from typing import BinaryIO

from . import content, execution, storage

_CONTROL = 8
_SHELL = b"#rices-v1\n"


def definition() -> bytes:
    try:
        return Path(__file__).with_name("integration.bash").read_bytes()
    except OSError as error:
        raise OSError(
            f"cannot read installed integration.bash ({error.strerror or error}). "
            "Run install.sh check for this installation."
        ) from error


def _channel() -> BinaryIO:
    info = os.fstat(_CONTROL)
    flags = fcntl.fcntl(_CONTROL, fcntl.F_GETFL)
    if not (
        stat.S_ISREG(info.st_mode)
        and stat.S_IMODE(info.st_mode) == 0o600
        and info.st_uid == os.geteuid()
        and info.st_nlink == info.st_size == 0
        and flags & os.O_ACCMODE == os.O_WRONLY
        and flags & os.O_APPEND
    ):
        raise OSError("invalid private Bash channel")
    return os.fdopen(_CONTROL, "wb", buffering=0)


def _write(channel: BinaryIO, data: bytes) -> None:
    if channel.write(data) != len(data):
        raise OSError("incomplete Bash channel write")


def _deliver(selected: storage.Selection, channel: BinaryIO) -> None:
    if selected.mode == "exec":
        _write(channel, b"C\n")
        expected = 2
    else:
        _write(channel, _SHELL)
        for block in content.shell_blocks(selected.script):
            _write(channel, block)
        expected = len(_SHELL) + selected.version.st_size
    channel.flush()
    if os.fstat(channel.fileno()).st_size != expected:
        raise OSError("incomplete Bash delivery")


def dispatch(name: str, arguments: list[str]) -> int:
    with _channel() as channel, storage.select(name) as selected:
        _deliver(selected, channel)
        channel.close()  # execv never returns to the context manager.
        if selected.mode == "exec":
            execution.run_selected(selected, arguments)
    return 0
