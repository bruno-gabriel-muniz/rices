"""Exercise the real installer in the distribution suite's disposable homes."""

from contextlib import suppress
import fcntl
import os
from select import select as wait_readable
import signal
import subprocess
import time
from zipfile import ZipFile

import pytest

from test_distribution import (ROOT, PYTHON, BASE, NEW, home, wheels, run, snapshot,
                               select, register, exercise)

SCRIPT = ["/bin/bash", ROOT / "install.sh"]
ENV = ["--env", "host"]


def command(action, *args, fails=False):
    return run(*SCRIPT, action, *ENV, *args, fails=fails)


def test_arguments(home):
    assert b"Usage" in run(*SCRIPT, "--help")
    for args in [[], ["bad"], ["--help", "x"], ["install", *ENV], ["check", "--env"],
                 ["check", *ENV, *ENV], ["check", *ENV, "--wheel", "x"],
                 ["check", *ENV, "--python", "a", "--python", "b"]]:
        run(*SCRIPT, *args, fails=True)
    for name in ("", ".", "..", "/a", "-x", "a:b", "a b", "a/b", "a\n", "$(touch bad)", "a"*65):
        assert b"--env" in run(*SCRIPT, "check", "--env", name, fails=True)
    assert not list(home.iterdir())


def test_install(home, wheels, monkeypatch):
    link = home.parent / "alias"
    link.symlink_to(home)
    monkeypatch.setenv("HOME", str(link))
    root = home / ".local/opt/rices/host"
    args = ["--wheel", wheels[0], "--python", PYTHON]
    assert b'export PATH="$HOME/.local/opt/rices/host/current/bin:$PATH"\n' in command("install", *args)
    assert [p.name for p in (root / "current/bin").iterdir()] == ["rices"]
    before = snapshot(home)
    select(root / "current")
    assert BASE.encode() in command("check")
    assert b"Already installed" in command("install", *args)
    command("install", "--wheel", wheels[1], fails=True)
    assert snapshot(home) == before


def test_conflicts(home, wheels):
    args = ["--wheel", wheels[0]]
    command("install", *args, "--python", "/missing", fails=True)
    root = home / ".local/opt/rices/host"
    root.mkdir(parents=True, mode=0o700)
    before = snapshot(home)
    command("install", *args, fails=True)
    assert snapshot(home) == before
    root.rmdir()
    root.symlink_to(home)
    command("install", *args, fails=True)
    assert root.is_symlink()


def removal(answer, success=False):
    result = subprocess.run([*SCRIPT, "uninstall", *ENV], input=answer,
                            capture_output=True, timeout=30)
    assert (result.returncode == 0) == success, result
    assert b"host" in result.stderr and b"current" in result.stderr


def size(root):
    return sum(p.lstat().st_blocks * 512 for p in [root, *root.rglob("*")])


def test_journey(home, wheels):
    base, new = wheels
    root = home / ".local/opt/rices/host"
    box = root.parent / "ubuntu-dev"
    for file in (".bashrc", ".profile", ".bash_profile", ".tool-versions"):
        (home / file).write_text("preserve")
    run(PYTHON, "-m", "venv", "--without-pip", "project")
    protected = snapshot(home)
    command("update", "--wheel", base, fails=True)
    command("install", "--wheel", base)
    assert BASE.encode() in command("check")
    first = size(root)
    assert b"No previous" in command("rollback", fails=True)
    select(root / "current")
    register()
    library = snapshot(home / "data")
    exercise()
    run(*SCRIPT, "install", "--env", "ubuntu-dev", "--wheel", base)
    other = snapshot(box)
    old = (root / "current").resolve()
    before = snapshot(old)
    command("update", "--wheel", new)
    print("Allocated bytes, first and additional:", first, size(root) - first)
    assert snapshot(old) == before and (root / "current").resolve() != old
    check = command("check")
    assert NEW.encode() in check and b"Rollback available" in check
    exercise()
    assert snapshot(home / "data") == library
    command("rollback")
    assert (root / "current").resolve() == old
    for slot in (box, root):
        select(slot / "current")
        exercise()
    before = snapshot(home)
    for answer in (b"", b"\n", b"no\n", b"yes"):
        removal(answer)
        assert snapshot(home) == before
    removal(b"yes\n", success=True)
    assert not root.exists() and snapshot(box) == other
    select(box / "current")
    exercise()
    command("install", "--wheel", base)
    select(root / "current")
    exercise()
    assert snapshot(home / "data") == library
    assert protected.items() <= snapshot(home).items()
    assert snapshot(box) == other


def modified(src, dst, target, old, new):
    with ZipFile(src) as source, ZipFile(dst, "w") as out:
        for name in source.namelist():
            data = source.read(name)
            if name.endswith(target):
                assert old in data
                data = data.replace(old, new)
            out.writestr(name, data)


def test_bad_wheels(home, wheels):
    base, new = wheels
    bad = home / new.name
    command("install", "--wheel", bad, fails=True)
    bad.write_bytes(b"invalid")
    command("install", "--wheel", bad, fails=True)
    modified(new, bad, "METADATA", b"Name: rices", b"Name: other")
    assert b"Wrong wheel" in command("install", "--wheel", bad, fails=True)
    command("install", "--wheel", base)
    link = home / ".local/opt/rices/host/current"
    old = link.resolve()
    before = snapshot(old)
    modified(new, bad, "METADATA", b">=3.11", b">=99")
    assert b"different Python" in command("update", "--wheel", bad, fails=True)
    modified(new, bad, "rices/__main__.py", b"import sys", b"raise RuntimeError()")
    assert b"validation failed" in command("update", "--wheel", bad, fails=True)
    assert link.resolve() == old and snapshot(old) == before
    select(link)


def test_tampering(home, wheels):
    root = home / ".local/opt/rices/host"
    command("install", "--wheel", wheels[0])
    old = (root / "current").resolve()
    command("update", "--wheel", wheels[1])
    link = root / "current"
    target = link.readlink()
    link.unlink()
    link.symlink_to(home)
    command("check", fails=True)
    command("uninstall", fails=True)
    link.unlink()
    link.symlink_to(target)
    unknown = link / "venv/mine"
    unknown.write_text("private")
    assert b"Unknown" in command("uninstall", fails=True)
    assert unknown.read_text() == "private"
    unknown.unlink()
    missing = home.parent / "previous"
    old.rename(missing)
    before = snapshot(home)
    result = subprocess.run([*SCRIPT, "check", *ENV], capture_output=True, timeout=30)
    assert result.returncode == 0, result
    assert b"recorded previous release is missing" in result.stderr
    assert b"Rollback available" not in result.stdout
    command("rollback", fails=True)
    assert snapshot(home) == before
    missing.rename(old)
    (old / "venv/bin/python").unlink()
    before = snapshot(home)
    result = subprocess.run([*SCRIPT, "check", *ENV], capture_output=True, timeout=30)
    assert result.returncode == 0, result
    assert b"Previous release present" in result.stdout
    assert b"Previous release integrity verified" not in result.stdout
    assert b"Rollback available" not in result.stdout
    assert b"Unknown, missing or modified" in result.stderr
    command("rollback", fails=True)
    assert snapshot(home) == before and link.readlink() == target
    (link / "bin/rices").write_text("touch bad")
    command("check", fails=True)
    assert not (home / "bad").exists()


def test_interrupted_update(home, wheels):
    command("install", "--wheel", wheels[0])
    link = home / ".local/opt/rices/host/current"
    old = link.resolve()
    wrapper = home / "python"
    wrapper.write_text('''#!/bin/bash
if [[ $3 == venv ]]; then
    kill -TERM "$PPID"
    exit 1
fi
exec /usr/bin/python3 "$@"
''')
    wrapper.chmod(0o700)
    proc = subprocess.run([*SCRIPT, "update", *ENV, "--python", wrapper, "--wheel", wheels[1]],
                          timeout=30, capture_output=True)
    assert proc.returncode == -signal.SIGTERM, proc
    assert link.resolve() == old
    select(link)


def wait_for_confirmation(pipe, expected, timeout=10):
    deadline = time.monotonic() + timeout
    received = b""
    while received != expected:
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not wait_readable([pipe], [], [], remaining)[0]:
            state = "incomplete confirmation" if received else "no confirmation"
            pytest.fail(f"Installer timed out: {state}. Stderr so far: {received!r}")
        block = os.read(pipe.fileno(), len(expected) - len(received))
        assert block, f"Installer closed stderr before confirmation: {received!r}"
        received += block
        assert expected.startswith(received), f"Unexpected installer stderr: {received!r}"


@pytest.mark.parametrize(("output", "closed", "message"), [
    (b"", False, "no confirmation"),
    (b"con", False, "incomplete confirmation"),
    (b"con", True, "closed stderr before confirmation"),
    (b"wrong prompt", False, "Unexpected installer stderr"),
])
def test_confirmation_wait_reports_failures(output, closed, message):
    read_fd, write_fd = os.pipe()
    with os.fdopen(read_fd, "rb", buffering=0) as stderr, os.fdopen(write_fd, "wb", buffering=0) as writer:
        writer.write(output)
        if closed:
            writer.close()
        with pytest.raises((pytest.fail.Exception, AssertionError), match=message):
            wait_for_confirmation(stderr, b"confirm: ", timeout=0.25)


def test_lock_and_confirmation(home, wheels):
    command("install", "--wheel", wheels[0])
    root = home / ".local/opt/rices/host"
    fd = os.open(root.parent, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        assert b"busy" in command("update", "--wheel", wheels[1], fails=True)
    finally:
        os.close(fd)
    release = (root / "current").readlink()
    expected = f"{release} {BASE} current\nRemove host at {root}? Type yes to confirm: ".encode()
    with subprocess.Popen([*SCRIPT, "uninstall", *ENV], stdin=subprocess.PIPE,
                          stderr=subprocess.PIPE, bufsize=0, start_new_session=True) as proc:
        try:
            wait_for_confirmation(proc.stderr, expected)
            command("update", "--wheel", wheels[1])
            _, error = proc.communicate(b"yes\n", timeout=30)
            assert proc.returncode and b"changed" in error
        except BaseException:
            with suppress(ProcessLookupError):
                os.killpg(proc.pid, signal.SIGKILL)
            raise
    assert NEW.encode() in command("check")


def test_optional_resource(home, wheels):
    command("install", "--wheel", wheels[0])
    slot = home / ".local/opt/rices/host/current"
    previous = slot.resolve()
    command("update", "--wheel", wheels[1])
    active = slot.readlink()
    resource, = (slot / "venv/lib").glob("python*/site-packages/rices/integration.bash")
    saved = home.parent / "integration.bash"
    resource.rename(saved)
    before = snapshot(home)
    result = subprocess.run([*SCRIPT, "check", *ENV], capture_output=True, timeout=30)
    assert result.returncode == 0, result
    assert b"Optional Bash" in result.stdout
    assert b"script not found" not in result.stderr
    assert b"Previous release integrity verified" in result.stdout
    assert b"Rollback available" not in result.stdout
    assert b"Rollback unavailable" in result.stderr
    assert b"Restore integration.bash" in result.stderr
    assert b"Unknown, missing or modified" in command("rollback", fails=True)
    assert snapshot(home) == before and slot.readlink() == active
    select(slot)
    command("uninstall", fails=True)
    assert snapshot(home) == before

    saved.rename(resource)
    pending = slot.parent / (".next-" + previous.name)
    pending.symlink_to(previous.name)
    before = snapshot(home)
    result = subprocess.run([*SCRIPT, "check", *ENV], capture_output=True, timeout=30)
    assert result.returncode == 0, result
    assert b"Rollback available" not in result.stdout
    assert b"cannot prepare selection" in result.stderr
    command("rollback", fails=True)
    assert snapshot(home) == before
    pending.unlink()
    assert b"Rollback available" in command("check")
    command("rollback")
    assert slot.resolve() == previous


def test_missing_tools_and_bundled_pip(home, wheels, monkeypatch):
    wrapper = home / "python3"
    wrapper.write_text('''#!/bin/bash
if [[ $3 == pip || ( $3 == ensurepip && -f "$HOME/missing" ) ]]; then exit 1; fi
exec /usr/bin/python3 "$@"
''')
    wrapper.chmod(0o700)
    monkeypatch.setenv("PATH", f"{home}:/usr/bin:/bin")
    flag = home / "missing"
    flag.touch()
    assert b"Need pip" in command("install", "--wheel", wheels[0], fails=True)
    assert not (home / ".local").exists()
    flag.unlink()
    assert b"bundled pip" in command("install", "--wheel", wheels[0])
    flag.touch()
    assert BASE.encode() in command("check")
    removal(b"yes\n", success=True)


def test_library_overlap(home, wheels, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(home / ".local/opt"))
    assert b"library" in command("install", "--wheel", wheels[0], fails=True)
    assert not (home / ".local").exists()


def test_unsafe_directories(home, wheels):
    parent = home / ".local"
    parent.mkdir()
    parent.chmod(0o777)
    command("install", "--wheel", wheels[0], fails=True)
    assert not list(parent.iterdir())
    parent.chmod(0o700)
    (parent / "opt").symlink_to(home)
    command("install", "--wheel", wheels[0], fails=True)
    assert not (home / "rices").exists()


def test_unlisted_module(home, wheels):
    bad = home / wheels[0].name
    bad.write_bytes(wheels[0].read_bytes())
    with ZipFile(bad, "a") as archive:
        archive.writestr("rices/private.py", b"")
    assert b"Unexpected wheel" in command("install", "--wheel", bad, fails=True)
    assert not (home / ".local").exists()


def test_license_format(home, wheels):
    base = wheels[0]
    bad = home / base.name
    for target, old, new in [
        ("licenses/LICENSE", b"2026", b"2025"),
        ("METADATA", b"License-Expression: MIT", b"License-Expression: ISC"),
        ("METADATA", b"License-File: LICENSE", b"License-File: OTHER"),
        ("METADATA", b"License-File: LICENSE", b"License-File: LICENSE\nLicense-File: LICENSE"),
        ("entry_points.txt", b":main", b":other"),
    ]:
        modified(base, bad, target, old, new)
        command("install", "--wheel", bad, fails=True)
    with ZipFile(base) as src, ZipFile(bad, "w") as dst:
        for name in src.namelist():
            if not name.endswith("/licenses/LICENSE"):
                dst.writestr(name, src.read(name))
    assert b"Missing wheel license" in command("install", "--wheel", bad, fails=True)
    assert not (home / ".local").exists()


def test_legacy_rollback(home, wheels):
    # Build the old layout independently, including a consistent RECORD.
    config = (ROOT / "pyproject.toml").read_text()
    (home / "pyproject.toml").write_text(
        "\n".join(line for line in config.splitlines() if not line.startswith("license")))
    (home / "README.md").write_text("Legacy fixture")
    (home / "rices").mkdir()
    for path in [*sorted((ROOT / "rices").glob("*.py")), ROOT / "rices/integration.bash"]:
        (home / "rices" / path.name).write_bytes(path.read_bytes())
    run(PYTHON, "-I", "-m", "pip", "wheel", "--no-build-isolation", "--no-index",
        "--no-cache-dir", "--no-deps", ".")
    legacy = home / wheels[0].name
    with ZipFile(legacy) as archive:
        assert not any("licenses/" in name for name in archive.namelist())
    command("install", "--wheel", legacy, "--python", PYTHON)
    current = home / ".local/opt/rices/host/current"
    old = current.resolve()
    before = snapshot(old)
    for wheel in wheels:
        command("update", "--wheel", wheel, "--python", PYTHON)
        assert b"Rollback available" in command("check")
    assert len(list(current.parent.glob("release-*"))) == 3
    command("rollback")
    assert current.resolve() != old
    command("rollback")
    assert current.resolve() == old and snapshot(old) == before
    assert b"No previous" in command("check")
    removal(b"yes\n", success=True)
