"""Replace the CLI process with the interpreter of a validated script."""

import os
import signal
from typing import NoReturn

from . import storage
from .content import interpreter_for


def run(name: str, arguments: list[str]) -> NoReturn:
    with storage.select(name) as selected:
        run_selected(selected, arguments)


def run_selected(selected: storage.Selection, arguments: list[str]) -> NoReturn:
    if selected.mode != "exec":
        raise OSError("shell integration required. Run: source <(rices --init bash)")
    script = selected.script
    command = interpreter_for(script.read(4096))
    script.seek(0)
    fd = script.fileno()
    path = f"/proc/self/fd/{fd}"
    # Only this descriptor needs to survive exec. The interpreter opens
    # the same inode through procfs, even if its library entry has moved.
    try:
        os.stat(path)
        os.set_inheritable(fd, True)
    except OSError as error:
        raise OSError(f"cannot expose stored script descriptor: {error.strerror}") from error
    # Python ignores these signals. Restore normal executable defaults.
    signals = (signal.SIGPIPE, signal.SIGXFSZ)
    previous = [signal.signal(sig, signal.SIG_DFL) for sig in signals]
    try:
        os.execv(command[0], [*command, path, *arguments])
    except OSError as error:
        raise OSError(
            f"cannot start interpreter {os.fsdecode(command[0])!r}: {error.strerror}"
        ) from error
    finally:
        for sig, disposition in zip(signals, previous):
            signal.signal(sig, disposition)
