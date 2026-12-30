"""Exercise the real installer in the distribution suite's disposable homes."""



from test_distribution import ROOT, PYTHON, BASE, home, wheels, run, snapshot, select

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
    assert b"export PATH" in command("install", *args)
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
