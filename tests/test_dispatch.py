"""Transport boundaries with real files and deterministic selection interleavings."""

import os
import tempfile
from pathlib import Path

import pytest

from rices import bash, storage


def test_missing_definition_preserves_resource_error(tmp_path, monkeypatch):
    monkeypatch.setattr(bash, "__file__", str(tmp_path / "bash.py"))
    with pytest.raises(OSError, match=r"cannot read installed integration\.bash") as caught:
        bash.definition()
    cause = caught.value.__cause__
    assert isinstance(cause, FileNotFoundError)
    assert cause.filename == str(tmp_path / "integration.bash")


@pytest.fixture
def channel(monkeypatch):
    with tempfile.TemporaryFile() as reader:
        fd = os.open(f"/proc/self/fd/{reader.fileno()}", os.O_APPEND | os.O_WRONLY)
        monkeypatch.setattr(bash, "_CONTROL", fd)
        try:
            yield reader
        finally:
            try:
                os.close(fd)
            except OSError:
                pass


@pytest.mark.parametrize("fault", ["linked", "read", "nonempty", "permissions", "pipe", "overwrite"])
def test_invalid_channel(fault, monkeypatch):
    with tempfile.NamedTemporaryFile(delete=False) as target:
        if fault == "nonempty":
            target.write(b"C\n")
        if fault == "permissions":
            os.fchmod(target.fileno(), 0o640)
    flags = os.O_RDONLY if fault == "read" else os.O_WRONLY
    fd = os.open(target.name, flags if fault == "overwrite" else flags | os.O_APPEND)
    if fault != "linked":
        os.unlink(target.name)
    if fault == "pipe":
        os.close(fd)
        other, fd = os.pipe()
        os.close(other)
    monkeypatch.setattr(bash, "_CONTROL", fd)
    try:
        with pytest.raises(OSError, match="invalid private"):
            bash.dispatch("missing", [])
    finally:
        os.close(fd)


@pytest.mark.parametrize("change", ["update", "remove", "switch", "rewrite"])
def test_pinned_delivery(change, monkeypatch, channel):
    original = b"#!/bin/bash\n" + b"#x\n" * 50000 + b"echo old"
    Path("source").write_bytes(original)
    storage.add("demo", "source", shell=True)
    Path("source").write_bytes(b"echo new")
    deliver = bash._deliver

    def interleave(selected, writer):
        if change == "update":
            storage.update("demo", "source")
        elif change == "rewrite":
            # Changing an already consumed block must not change the bytes sent.
            blocks = bash.content.shell_blocks

            def mutate(script):
                for block in blocks(script):
                    with open(f"/proc/self/fd/{script.fileno()}", "r+b") as other:
                        other.write(b"\0")
                    yield block

            monkeypatch.setattr(bash.content, "shell_blocks", mutate)
        else:
            with storage.select_for_removal("demo") as (_, remove):
                remove()
            if change == "switch":
                storage.add("demo", "source")
        deliver(selected, writer)

    monkeypatch.setattr(bash, "_deliver", interleave)
    assert bash.dispatch("demo", []) == 0
    assert channel.read() == b"#rices-v1\n" + original
    if change == "remove":
        with pytest.raises(FileNotFoundError), storage.select("demo"):
            pass
    elif change != "rewrite":
        with storage.select("demo") as new:
            assert new.mode == ("exec" if change == "switch" else "shell")
            assert new.script.read() == b"echo new"


@pytest.mark.parametrize("fault", ["short", "write", "read", "size", "flush", "close"])
def test_failed_producer(fault, monkeypatch, channel):
    Path("source").write_bytes(b"touch ran\n" + b"#" * 8192)
    storage.add("demo", "source", shell=True)
    deliver = bash._deliver

    def fail(*args):
        raise OSError(fault)

    def inject(selected, writer):
        write = writer.write
        read = selected.script.read
        if fault == "short":
            monkeypatch.setattr(writer, "write", lambda data: write(data[:-1]))
        elif fault in {"read", "size"}:
            def read_once(n):
                monkeypatch.setattr(selected.script, "read", fail if fault == "read" else lambda n: b"")
                return read(n)
            monkeypatch.setattr(selected.script, "read", read_once)
        elif fault == "close":
            close = writer.close

            def late_failure():
                close()
                fail()

            monkeypatch.setattr(writer, "close", late_failure)
        else:
            monkeypatch.setattr(writer, fault, fail)
        deliver(selected, writer)

    monkeypatch.setattr(bash, "_deliver", inject)
    with pytest.raises(OSError, match="incomplete" if fault in {"short", "size"} else fault):
        bash.dispatch("demo", [])
    if fault in {"read", "size", "flush", "close"}:
        assert channel.read().startswith(b"#rices-v1\ntouch ran")
