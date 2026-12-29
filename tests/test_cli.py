import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def cli(*args, code=0, stdout=subprocess.PIPE):
    result = subprocess.run(
        [sys.executable, "-m", "rices", *args],
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        stdin=subprocess.DEVNULL, stdout=stdout, stderr=subprocess.PIPE, timeout=10,
    )
    assert result.returncode == code, result.stderr
    assert b"Traceback" not in result.stderr
    if code:
        assert result.stderr and not result.stdout
    else:
        assert not result.stderr
    return result.stdout


def test_empty(library):
    assert cli("list") == b""
    cli("read", "unknown", code=1)
    assert not library.parents[1].exists()
    library.parent.mkdir(parents=True, mode=0o700)
    library.mkdir(mode=0o700)
    assert cli("list") == b""
    assert not list(library.iterdir())


def test_journey(tmp_path, library, monkeypatch):
    source = Path("my script")
    marker = tmp_path / "ran"
    content = f"#!/bin/sh\ntouch '{marker}'".encode()
    source.write_bytes(content)
    source.chmod(0o755)
    assert cli("add", "cafe\u0301 quente", source) == b""
    assert source.read_bytes() == content
    assert stat.S_IMODE(source.stat().st_mode) == 0o755
    source.write_bytes(b"changed")
    for name in ("café quente", "cafe\u0301 quente"):
        cli("add", name, source, code=1)
        assert cli("read", name) == content
    source.rename("moved")
    assert cli("read", "café quente") == content
    Path("moved").unlink()
    monkeypatch.chdir(library.parent)
    assert cli("list") == "café quente\n".encode()
    assert cli("read", "café quente") == content
    assert not marker.exists()


def test_order_and_data():
    Path("file").touch()
    for name in ("z", "Z", "Add", "$(touch ran)", "Á", "a  b"):
        cli("add", name, "file")
    assert cli("list") == "$(touch ran)\nAdd\nZ\na  b\nz\nÁ\n".encode()
    assert cli("read", "Z") == b""
    assert not Path("ran").exists()


@pytest.mark.parametrize("xdg", [None, "", "relative", "absolute"])
def test_location_and_modes(xdg, monkeypatch, library, tmp_path):
    base = tmp_path / ".local/share"
    if xdg == "absolute":
        base = library.parents[1]
        monkeypatch.delenv("HOME")
    elif xdg is None:
        monkeypatch.delenv("XDG_DATA_HOME")
    else:
        monkeypatch.setenv("XDG_DATA_HOME", xdg)
    base.mkdir(parents=True)
    base.chmod(0o751)
    Path("file").write_bytes(bytes(range(256)) * 1024)
    cli("add", "binary", "file")
    with open("out", "wb") as output:
        cli("read", "binary", stdout=output)
    assert Path("out").read_bytes() == Path("file").read_bytes()
    for path, mode in [(".", 0o751), ("rices", 0o700), ("rices/scripts", 0o700),
                       ("rices/scripts/binary", 0o600)]:
        assert stat.S_IMODE((base / path).stat().st_mode) == mode


@pytest.mark.parametrize("args", [
    (), ("",), ("../outside",), ("update",), ("remove",), ("read",), ("list", "extra"), ("add", "x"),
    ("read", "../outside"), ("add", "add", "file"), ("read", "-x"),
])
def test_usage(args, library):
    cli(*args, code=2)
    assert not library.exists()


@pytest.mark.parametrize("command", [(), ("add",), ("list",), ("read",)])
def test_help(command):
    assert b"usage:" in cli(*command, "--help")


def test_bad_sources(library):
    Path("link").symlink_to("file")
    Path("file").touch()
    os.mkfifo("fifo")
    for source in ("missing", ".", "link", "fifo"):
        cli("add", "new", source, code=1)
    assert not library.exists()


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses file mode checks")
def test_permissions(library):
    Path("file").touch(mode=0)
    cli("add", "new", "file", code=1)
    Path("file").chmod(0o600)
    cli("add", "old", "file")
    library.chmod(0o500)
    try:
        cli("add", "new", "file", code=1)
    finally:
        library.chmod(0o700)
    assert cli("list") == b"old\n"


def test_output_failure():
    Path("file").write_bytes(b"no newline")
    cli("add", "x", "file")
    with open("/dev/full", "wb") as output:
        cli("read", "x", stdout=output, code=1)


def test_bad_environment(monkeypatch):
    monkeypatch.delenv("XDG_DATA_HOME")
    monkeypatch.delenv("HOME")
    cli("list", code=1)
    monkeypatch.setenv("HOME", str(Path.cwd()) + "/../outside")
    cli("list", code=1)


@pytest.mark.parametrize("suffix", ["user", ""])
def test_symlink_in_home(tmp_path, monkeypatch, suffix):
    home = tmp_path / "physical" / suffix
    home.mkdir(parents=True)
    alias = tmp_path / "alias"
    alias.symlink_to(tmp_path / "physical")
    monkeypatch.setenv("HOME", str(alias / suffix))
    monkeypatch.delenv("XDG_DATA_HOME")
    Path("source").write_bytes(b"example")
    cli("add", "demo", "source")
    assert (home / ".local/share/rices/scripts/demo").read_bytes() == b"example"
    assert cli("list") == b"demo\n"
    assert cli("read", "demo") == b"example"


@pytest.mark.parametrize("component", [".local", ".local/share"])
def test_symlink_below_home(tmp_path, monkeypatch, component):
    monkeypatch.delenv("XDG_DATA_HOME")
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / component
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(target)
    Path("source").write_bytes(b"example")
    cli("add", "demo", "source", code=1)
    assert not list(target.iterdir())
