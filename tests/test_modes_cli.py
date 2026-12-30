import os
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

from test_remove_cli import read_line_with_timeout

CLI = Path(sys.executable).with_name("rices")


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    for variable in ("PYTHONPATH", "BASH_ENV", "ENV"):
        monkeypatch.delenv(variable, raising=False)


def invoke(*args, answer=b"", code=0):
    result = subprocess.run([CLI, *args], input=answer, capture_output=True, timeout=10)
    assert result.returncode == code, result.stderr
    assert b"Traceback" not in result.stderr
    if code or args[0] == "remove":
        assert result.stderr and not result.stdout
    else:
        assert not result.stderr
    return result


def test_installed_modes(library):
    assert invoke("list", "--long").stdout == b""
    invoke("read", "init", code=1)
    assert not library.parent.exists()
    source = Path("source")
    body = b"#!/usr/bin/env bash\ntouch ran\n#\xff"
    source.write_bytes(body)
    assert not invoke("add", "--shell", "cafe\u0301 quente", source).stdout
    shell = library.parent / "shell"
    target = shell / "café quente"
    for path, mode in [(shell, 0o700), (library, 0o700), (target, 0o600)]:
        assert stat.S_IMODE(path.stat().st_mode) == mode
        assert path.stat().st_uid == os.geteuid()
    assert target.stat().st_nlink == 1
    assert invoke("read", "café quente").stdout == body
    invoke("add", "café quente", source, code=1)
    source.write_bytes(b"printf '%s\\n' \"$@\"")
    invoke("add", "init", source)
    invoke("add", "--shell", "init", source, code=1)
    source.write_bytes(b"\0binary")
    invoke("add", "backup", source)
    assert invoke("read", "backup").stdout == b"\0binary"
    assert invoke("list").stdout == "backup\ncafé quente\ninit\n".encode()
    detailed = "exec\tbackup\nshell\tcafé quente\nexec\tinit\n".encode()
    assert invoke("list", "--long").stdout == detailed
    assert invoke("init", "--shell", "--long", "").stdout == b"--shell\n--long\n\n"
    error = invoke("café quente", "--help", code=1).stderr
    assert b"shell integration required" in error and b"source <(rices --init bash)" in error
    invoke("update", "café quente", source, code=1)
    assert invoke("read", "café quente").stdout == body
    source.write_bytes(b"touch ran")
    assert not invoke("update", "café quente", source).stdout
    assert invoke("read", "café quente").stdout == b"touch ran"
    assert invoke("list", "--long").stdout == detailed
    assert b"cancelled" in invoke("remove", "café quente", answer=b"n\n").stderr
    invoke("remove", "café quente", code=1)
    assert target.exists()
    assert b"shell" in invoke("remove", "café quente", answer=b"yes\n").stderr
    assert not target.exists()
    invoke("remove", "init", answer=b"y\n")
    assert invoke("list", "--long").stdout == b"exec\tbackup\n"
    assert not Path("ran").exists()


@pytest.mark.parametrize("args", [
    ("add", "--she", "x", "file"), ("list", "--lo"), ("add", "--shell", "x"),
    ("update", "--shell", "x", "file"), ("--init", "fish"), ("--init", "bash", "x"),
    ("--ini", "bash"), ("--init",), ("--_bash-v1", "add"), ("--_bash-v2", "x"),
])
def test_options_are_exact(args, library):
    invoke(*args, code=2)
    assert not library.parent.exists()


def test_conflict_is_actionable_and_never_partial(library):
    Path("source").write_bytes(b"touch ran")
    invoke("add", "--shell", "z", "source")
    invoke("add", "a", "source")
    duplicate = library / "z"
    duplicate.touch(mode=0o600)
    duplicate.write_bytes(b"touch ran")
    for args in [
        ("list",), ("list", "--long"), ("read", "z"), ("z",), ("remove", "z"),
        ("update", "z", "source"), ("add", "z", "source"),
    ]:
        error = invoke(*args, code=1, answer=b"yes\n").stderr
        assert b"scripts/" in error and b"shell/" in error and b"Permanently" not in error
    assert duplicate.exists() and (library.parent / "shell/z").exists()
    assert not Path("ran").exists()


@pytest.mark.parametrize("interrupt", [True, False])
def test_pending_shell_removal(interrupt):
    Path("source").touch()
    invoke("add", "--shell", "init", "source")
    with subprocess.Popen(
        [CLI, "remove", "init"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, bufsize=0,
    ) as pending:
        try:
            deadline = time.monotonic() + 10
            assert b"shell script 'init'" in read_line_with_timeout(pending.stderr, deadline)
            assert b"cannot be undone" in read_line_with_timeout(pending.stderr, deadline)
            if interrupt:
                pending.send_signal(signal.SIGINT)
                out, err = pending.communicate(timeout=10)
                assert pending.returncode == 130 and b"interrupted" in err
                assert invoke("list", "--long").stdout == b"shell\tinit\n"
            else:
                invoke("remove", "init", answer=b"y\n")
                invoke("add", "init", "source")
                out, err = pending.communicate(b"yes\n", timeout=10)
                assert pending.returncode == 1 and b"changed" in err
                assert invoke("list", "--long").stdout == b"exec\tinit\n"
            assert not out
        finally:
            if pending.poll() is None:
                pending.kill()


def test_bad_shell_content_can_be_inspected_and_repaired(library):
    source = Path("source")
    source.write_bytes(b"#!/bin/sh\ntouch ran")
    assert b"Bash" in invoke("add", "--shell", "x", source, code=1).stderr
    assert invoke("list").stdout == b""
    target = library.parent / "shell/x"
    target.touch(mode=0o600)
    target.write_bytes(source.read_bytes())
    assert invoke("read", "x").stdout == source.read_bytes()
    invoke("x", code=1)
    source.write_bytes(b"#!/usr/bin/bash\ntouch ran")
    invoke("update", "x", source)
    assert target.read_bytes() == source.read_bytes()
    assert not Path("ran").exists()
