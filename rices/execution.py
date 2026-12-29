"""Replace the CLI process with the interpreter of a validated script."""

import os
import signal
from typing import NoReturn

from . import storage


def _interpreter(prefix: bytes) -> list[bytes]:
    if prefix.startswith(b"#!"):
        line = prefix.partition(b"\n")[0]
        declaration = line[2:].strip(b" \t")
        if (
            len(line) > 255
            or not declaration.startswith(b"/")
            or any((byte < 32 and byte != 9) or byte == 127 for byte in line)
        ):
            raise OSError("invalid shebang (expected an absolute interpreter path)")
        # Split only on spaces/tabs, preserving a single optional argument verbatim.
        interpreter = declaration.replace(b"\t", b" ").partition(b" ")[0]
        argument = declaration[len(interpreter):].lstrip(b" \t")
        return [interpreter, argument] if argument else [interpreter]
    if b"\0" in prefix:
        raise OSError("binary script without a supported shebang")
    return [b"/bin/bash"]


def run(name: str, arguments: list[str]) -> NoReturn:
    with storage.open_script(name) as script:
        command = _interpreter(script.read(4096))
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
