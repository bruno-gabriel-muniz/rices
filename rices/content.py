"""Interpreter declaration and persistent script policy."""

from collections.abc import Iterator
from typing import BinaryIO


def interpreter_for(prefix: bytes) -> list[bytes]:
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


def validate_shell(script: BinaryIO) -> None:
    for _ in shell_blocks(script):
        pass


def shell_blocks(script: BinaryIO) -> Iterator[bytes]:
    """Yield the exact blocks checked, including the shebang prefix."""
    prefix = script.read(4096)
    if prefix.startswith(b"#!") and interpreter_for(prefix) not in (
        [b"/bin/bash"], [b"/usr/bin/bash"], [b"/usr/bin/env", b"bash"],
    ):
        raise OSError("shell scripts require a Bash shebang without options")
    block = prefix
    while block:
        if b"\0" in block:
            raise OSError("shell scripts cannot contain NUL bytes")
        yield block
        block = script.read(65536)
