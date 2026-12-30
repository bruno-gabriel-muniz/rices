import os
import select
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from test_cli import cli
from test_update_cli import source


def invoke(*args, answer=b""):
    return subprocess.run(
        [sys.executable, "-m", "rices", *args], input=answer,
        capture_output=True, timeout=10,
    )


PROMPT = "Permanently remove 'café quente'?\nThis action cannot be undone. [y/N]\n".encode()


@pytest.mark.parametrize(("answer", "code", "diagnostic"), [
    (b"y\n", 0, b""), (b"  YeS \t\n", 0, b""), (b"Y\n", 0, b""),
    (b"N\n", 0, b"cancelled"), (b" NO \n", 0, b"cancelled"),
    (b"\n", 0, b"cancelled"), (b" \t\n", 0, b"cancelled"),
    (b"yep\ny\n", 1, b"invalid"), (b"", 1, b"end of input"),
    (b"yes", 1, b"end of input"),
])
def test_remove_answers(answer, code, diagnostic, source, library):
    cli("add", "other", source)
    result = invoke("remove", "cafe\u0301 quente", answer=answer)
    assert result.returncode == code
    assert result.stdout == b""
    assert result.stderr.startswith(PROMPT)
    assert diagnostic in result.stderr[len(PROMPT):]
    assert b"Traceback" not in result.stderr
    assert source.exists()
    assert cli("read", "other") == source.read_bytes()
    if not diagnostic:
        assert cli("list") == b"other\n"
    else:
        assert cli("read", "café quente") == source.read_bytes()


@pytest.mark.parametrize(("name", "code"), [("unknown", 1), ("../outside", 2)])
def test_remove_validates_before_prompt(name, code, library):
    result = invoke("remove", name, answer=b"y\n")
    assert result.returncode == code
    assert not result.stdout
    assert b"Permanently" not in result.stderr
    assert b"Traceback" not in result.stderr
    assert not library.exists()


def test_unsafe_target_is_preserved(source, library):
    target = library / "café quente"
    target.unlink()
    target.symlink_to(source.absolute())
    cli("update", "café quente", source, code=1)
    result = invoke("remove", "café quente", answer=b"yes\n")
    assert result.returncode == 1
    assert b"Permanently" not in result.stderr
    assert target.is_symlink()
    assert source.exists()


def read_line_with_timeout(pipe, deadline):
    line = bytearray()
    while not line.endswith(b"\n"):
        remaining = deadline - time.monotonic()
        assert remaining > 0 and select.select([pipe], [], [], remaining)[0], (
            f"Timed out before complete CLI line: {bytes(line)!r}"
        )
        byte = os.read(pipe.fileno(), 1)
        assert byte, f"CLI closed the pipe before complete line: {bytes(line)!r}"
        line.extend(byte)
    return bytes(line)


@pytest.mark.parametrize("change", ["interrupt", "update", "remove", "readd"])
def test_confirmation_races(change, source, library):
    with subprocess.Popen(
        [sys.executable, "-m", "rices", "remove", "café quente"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        bufsize=0,
    ) as pending:
        try:
            deadline = time.monotonic() + 10
            for line in PROMPT.splitlines(keepends=True):
                assert read_line_with_timeout(pending.stderr, deadline) == line
            if change == "interrupt":
                pending.send_signal(signal.SIGINT)
                out, err = pending.communicate(timeout=10)
                assert pending.returncode == 130
                assert b"interrupted" in err
            else:
                if change == "update":
                    source.write_bytes(b"replacement")
                    cli("update", "café quente", source)
                else:
                    assert invoke("remove", "café quente", answer=b"y\n").returncode == 0
                    if change == "readd":
                        cli("add", "café quente", source)
                out, err = pending.communicate(b"y\n", timeout=10)
                assert pending.returncode == 1
                assert b"changed or disappeared" in err
            assert out == b""
            assert b"Traceback" not in err
            if change == "remove":
                assert cli("list") == b""
            else:
                assert cli("read", "café quente") == source.read_bytes()
        finally:
            if pending.poll() is None:
                pending.kill()


def test_update_cannot_recreate_removed_entry(monkeypatch, source, library):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    from rices import storage

    started = Event()
    resume = Event()

    def pause_copy(original, copy):
        copy.write(original.read())
        started.set()
        assert resume.wait(10)

    monkeypatch.setattr(storage.shutil, "copyfileobj", pause_copy)
    with ThreadPoolExecutor() as pool:
        pending = pool.submit(storage.update, "café quente", source)
        try:
            assert started.wait(10)
            assert invoke("remove", "café quente", answer=b"y\n").returncode == 0
        finally:
            resume.set()
        with pytest.raises(OSError, match="changed or disappeared"):
            pending.result(timeout=10)
    assert cli("list") == b""
    assert not list(library.iterdir())
    assert source.exists()


@pytest.mark.parametrize("command", ["update", "remove"])
def test_open_execution_survives_mutation(command, source):
    wrapper = Path("interpreter").absolute()
    wrapper.write_text(
        'printf "ready\\n"\n'
        'IFS= read -r resume || exit 3\n'
        'exec /bin/bash "$1"\n'
    )
    source.write_text(f"#!/bin/bash {wrapper}\nprintf 'old version\\n'\n")
    cli("update", "café quente", source)
    with subprocess.Popen(
        [sys.executable, "-m", "rices", "café quente"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        bufsize=0,
    ) as running:
        try:
            assert read_line_with_timeout(running.stdout, time.monotonic() + 10) == b"ready\n"
            if command == "update":
                source.write_bytes(b"printf 'new version\\n'\n")
                cli("update", "café quente", source)
                assert cli("café quente") == b"new version\n"
            else:
                assert invoke("remove", "café quente", answer=b"y\n").returncode == 0
                cli("café quente", code=1)
            out, err = running.communicate(b"resume\n", timeout=10)
            assert (running.returncode, out, err) == (0, b"old version\n", b"")
        finally:
            if running.poll() is None:
                running.kill()


def test_installed_journey(library, monkeypatch):
    executable = Path(sys.executable).with_name("rices")
    monkeypatch.delenv("PYTHONPATH", raising=False)
    name = "meu projeto"
    original = Path("original")
    replacement = Path("replacement")
    first = b"printf 'first: %s\\n' \"$1\"\n"
    second = b"#!/bin/sh\nprintf 'second: %s\\n' \"$1\"\n"
    original.write_bytes(first)
    replacement.write_bytes(second)

    def installed(*args, answer=b"", code=0):
        result = subprocess.run(
            [executable, *args], input=answer, capture_output=True, timeout=10,
        )
        assert result.returncode == code, result.stderr
        assert b"Traceback" not in result.stderr
        if code:
            assert not result.stdout and result.stderr
        elif args[0] != "remove":
            assert not result.stderr
        return result

    assert installed("add", name, original).stdout == b""
    original.unlink()
    assert installed("list").stdout == b"meu projeto\n"
    assert installed("read", name).stdout == first
    assert installed(name, "--help").stdout == b"first: --help\n"
    assert installed("update", name, replacement).stdout == b""
    assert installed("read", name).stdout == second
    assert installed(name, "two words").stdout == b"second: two words\n"
    cancelled = installed("remove", name, answer=b"\n")
    assert not cancelled.stdout and b"cancelled" in cancelled.stderr
    assert installed(name).stdout == b"second: \n"
    confirmed = installed("remove", name, answer=b"YES\n")
    assert not confirmed.stdout and name.encode() in confirmed.stderr
    assert installed("list").stdout == b""
    installed("read", name, code=1)
    installed("update", name, replacement, code=1)
    installed(name, code=1)
    assert library.is_dir() and not list(library.iterdir())
    assert replacement.read_bytes() == second
