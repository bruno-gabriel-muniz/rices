import os
import pty
import select
import signal
import stat
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

import pytest

from rices import execution
from rices.__main__ import main
from test_cli import ROOT, cli


@pytest.fixture(autouse=True)
def interpreter_environment(monkeypatch):
    monkeypatch.delenv("BASH_ENV", raising=False)
    monkeypatch.delenv("ENV", raising=False)
    monkeypatch.setenv("PATH", os.defpath)


def register(name, content):
    Path("source").write_bytes(content)
    cli("add", name, "source")


def run(*args, stdin=b""):
    return subprocess.run(
        [sys.executable, "-m", "rices", *args], input=stdin, capture_output=True,
        env={**os.environ, "PYTHONPATH": str(ROOT)}, timeout=10,
    )


def test_execution_journey(library, monkeypatch, tmp_path):
    name = "meu projeto"
    content = b"""#!/bin/bash
printf '<%s>\n' "$@"
IFS= read -r line
printf '%s\n' "$line" "$PWD" "$RICES_TEST_ENV"
printf 'aviso\n' >&2
exit 7
"""
    register(name, content)
    Path("source").unlink()
    work = tmp_path / "outra pasta"
    work.mkdir()
    monkeypatch.chdir(work)
    monkeypatch.setenv("RICES_TEST_ENV", "valor do ambiente")
    result = run(name, "Bruno", "com espaços", "", "-x", "--option=value",
                 "--help", "--", '$(touch ran); * " &', stdin=b"entrada\n")
    assert result.returncode == 7
    lines = result.stdout.decode().splitlines()
    assert lines[:8] == [
        "<Bruno>", "<com espaços>", "<>", "<-x>", "<--option=value>",
        "<--help>", "<-->", '<$(touch ran); * " &>',
    ]
    assert lines[8:] == ["entrada", str(work), "valor do ambiente"]
    assert result.stderr == b"aviso\n"
    assert not Path("ran").exists()
    assert stat.S_IMODE((library / name).stat().st_mode) == 0o600
    assert cli("list") == b"meu projeto\n"
    assert cli("read", name) == content
    assert b"usage:" in cli("--help")


@pytest.mark.parametrize("header", [b"", b"#!/usr/bin/bash\n", b"#!/usr/bin/env bash\n"])
def test_bash(header):
    register("bash exemplo", header + b'printf "%s" "${BASH_VERSION:+bash}"')
    assert cli("bash exemplo") == b"bash"


def test_python(monkeypatch):
    monkeypatch.setenv("PATH", os.pathsep.join([str(Path(sys.executable).parent), os.defpath]))
    register("python exemplo", b"#!/usr/bin/env python3\nimport sys\nprint(sys.argv[1])\n")
    assert cli("python exemplo", "oi") == b"oi\n"


def test_single_shebang_argument():
    register("opção", b"#!/bin/bash -e\nfalse\nprintf ignorado")
    result = run("opção")
    assert (result.returncode, result.stdout, result.stderr) == (1, b"", b"")


def test_shebang_argument_is_literal(tmp_path):
    interpreter = tmp_path / "interpretador"
    interpreter.write_bytes(b'#!/bin/bash\nprintf "<%s>" "$1"')
    interpreter.chmod(0o700)
    register("opção literal", b"#! \t" + os.fsencode(interpreter) + b"\tum  'dois' \t\n")
    assert cli("opção literal") == b"<um  'dois'>"


@pytest.mark.parametrize(("content", "message"), [
    (b"#! \t\n", b"invalid shebang"),
    (b"#!bash\n", b"invalid shebang"),
    (b"#!/bin/bash\r\n", b"invalid shebang"),
    (b"#!/" + b"x" * 253 + b"\n", b"invalid shebang"),
    (b"\x7fELF\x00data", b"binary script"),
    (b"#!/bin/bash\x00\n", b"invalid shebang"),
    (b"#!/does-not-exist\n", b"cannot start interpreter"),
])
def test_rejected_scripts(content, message):
    register("recusado", content + b"\nprintf executado")
    result = run("recusado")
    assert (result.returncode, result.stdout) == (1, b"")
    assert message in result.stderr
    assert b"Traceback" not in result.stderr


def test_non_executable_interpreter(tmp_path):
    interpreter = tmp_path / "interpretador"
    interpreter.write_bytes(b"#!/bin/bash\n")
    interpreter.chmod(0o600)
    register("recusado", b"#!" + os.fsencode(interpreter) + b"\n")
    result = run("recusado")
    assert (result.returncode, result.stdout) == (1, b"")
    assert b"cannot start interpreter" in result.stderr
    assert b"Traceback" not in result.stderr


@pytest.mark.parametrize(("mode", "code"), [(0o600, 126), (None, 127)])
def test_env_errors(tmp_path, monkeypatch, mode, code):
    target = tmp_path / "rics-test-missing-interpreter"
    if mode is not None:
        target.touch(mode=mode)
    monkeypatch.setenv("PATH", str(tmp_path))
    register("via env", b"#!/usr/bin/env rics-test-missing-interpreter\n")
    result = run("via env")
    assert (result.returncode, result.stdout) == (code, b"")
    assert os.fsencode(target.name) in result.stderr


def test_missing():
    result = run("inexistente")
    assert (result.returncode, result.stdout) == (1, b"")
    assert result.stderr == b"rices: script not found\n"


@pytest.mark.parametrize("kind", ["mode", "symlink", "hardlink", "fifo"])
def test_unsafe(library, kind):
    register("inseguro", b"printf executado")
    path = library / "inseguro"
    if kind == "mode":
        path.chmod(0o644)
    elif kind == "hardlink":
        os.link(path, "outro")
    else:
        path.unlink()
        if kind == "symlink":
            path.symlink_to(Path("source").resolve())
        else:
            os.mkfifo(path, 0o600)
    cli("inseguro", code=1)


def test_descriptor_still_refers_to_validated_copy(library, monkeypatch):
    register("demo", b"printf antigo")

    def replace_before_exec(interpreter, arguments):
        assert interpreter == b"/bin/bash"
        (library / "demo").rename(library / "anterior")
        (library / "demo").write_bytes(b"printf novo")
        path = Path(arguments[1])
        assert os.get_inheritable(int(path.name))
        assert path.read_bytes() == b"printf antigo"
        raise OSError(13, "Permission denied")

    monkeypatch.setattr(os, "execv", replace_before_exec)
    with pytest.raises(OSError, match="cannot start interpreter"):
        execution.run("demo", [])


@pytest.mark.parametrize(("failure", "code", "message"), [
    (OSError(5, "Input/output error"), 1, "Input/output error"),
    (KeyboardInterrupt(), 130, "interrupted"),
])
def test_pre_exec_failure(monkeypatch, capsys, failure, code, message):
    class Unreadable:
        def read(self, size):
            raise failure

    @contextmanager
    def select(name):
        from types import SimpleNamespace
        yield SimpleNamespace(mode="exec", script=Unreadable())

    monkeypatch.setattr(execution.storage, "select", select)
    monkeypatch.setattr(sys, "argv", ["rices", "demo"])
    assert main() == code
    assert capsys.readouterr() == ("", f"rices: {message}\n")


def test_terminal_and_interrupt():
    register("terminal", b'[[ -t 0 && -t 1 && -t 2 ]] || exit 8\nprintf pronto\nread -r line\n')
    terminal, slave = pty.openpty()
    try:
        with subprocess.Popen(
            [sys.executable, "-m", "rices", "terminal"],
            stdin=slave, stdout=slave, stderr=slave,
            env={**os.environ, "PYTHONPATH": str(ROOT)},
        ) as process:
            try:
                assert select.select([terminal], [], [], 10)[0]
                assert os.read(terminal, 1024) == b"pronto"
                process.send_signal(signal.SIGINT)
                assert process.wait(timeout=10) == -signal.SIGINT
            finally:
                if process.poll() is None:
                    process.kill()
    finally:
        os.close(slave)
        os.close(terminal)


def test_selected_descriptor_cannot_be_inherited(monkeypatch):
    register("demo", b"touch ran")

    def deny(fd, inheritable):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(os, "set_inheritable", deny)
    with pytest.raises(OSError, match="cannot expose stored script descriptor"):
        execution.run("demo", [])
    assert not Path("ran").exists()
