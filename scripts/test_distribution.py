"""Standalone wheel journeys. Run separately from the functional suite."""

import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
PYTHON = Path(sys.executable)
BASE = tomllib.loads((ROOT / "pyproject.toml").read_text("utf8"))["project"]["version"]
NEW = BASE + (".upgrade" if "+" in BASE else "+upgrade")
EXPECTED_RELEASE = os.environ.get("RICES_EXPECTED_VERSION")
PIP = ["-I", "-m", "pip", "--isolated"]
INSTALL = ["install", "--no-index", "--no-deps"]
COMMON = b'echo exec >> "$HOME/events"\nprintf "%s" "$1"\n#\xff'
SHELL = b'echo shell >> "$HOME/events"\nsource "$HOME/project/bin/activate"\n'


def run(*args, fails=False):
    result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    if fails:
        assert result.returncode and result.stderr, result
        return result.stderr
    assert result.returncode == 0, result
    return result.stdout


def bash(body, *args, **kwargs):
    return run("/bin/bash", "--noprofile", "--norc", "-ec", body, "test", *args, **kwargs)


@pytest.fixture
def home(tmp_path, monkeypatch):
    path = tmp_path / "shared home"
    path.mkdir()
    monkeypatch.chdir(path)
    for key in list(os.environ):
        monkeypatch.delenv(key)
    for key, value in dict(HOME=path, XDG_DATA_HOME=path / "data", PATH="/usr/bin:/bin",
                           XDG_CACHE_HOME=tmp_path / "cache", LANG="C.UTF-8", PIP_CONFIG_FILE=os.devnull).items():
        monkeypatch.setenv(key, str(value))
    return path


@pytest.fixture(scope="module")
def wheels(tmp_path_factory):
    work = tmp_path_factory.mktemp("wheel")
    repo = work / "sources"
    (repo / "scripts").mkdir(parents=True)
    for name in ("scripts/build-wheel.py", "pyproject.toml", "README.md", "LICENSE"):
        shutil.copyfile(ROOT / name, repo / name)
    shutil.copytree(ROOT / "rices", repo / "rices", ignore=shutil.ignore_patterns("__pycache__"))
    (repo / "rices/private.py").write_text("unrelated")
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(work)
        patch.setenv("HOME", str(work))
        patch.setenv("XDG_DATA_HOME", str(work / "data"))
        patch.delenv("PYTHONPATH", raising=False)
        run(PYTHON, ROOT / "scripts/build-wheel.py", work)
        config = repo / "pyproject.toml"
        original = config.read_text("utf8")
        upgraded, count = re.subn(
            rf"""^([ \t]*version[ \t]*=[ \t]*)(["']){re.escape(BASE)}\2""",
            lambda match: f'{match[1]}"{NEW}"', original, flags=re.MULTILINE,
        )
        assert count == 1 and tomllib.loads(upgraded)["project"]["version"] == NEW
        config.write_text(upgraded, encoding="utf8")
        run(PYTHON, repo / "scripts/build-wheel.py", work)
    return tuple(work / f"rices-{v}-py3-none-any.whl" for v in (BASE, NEW))


def snapshot(root):
    def content(path):
        if path.is_symlink():
            return path.readlink()
        if path.is_file():
            return hashlib.sha256(path.read_bytes()).digest()
    return {p.relative_to(root): (p.lstat().st_mode, content(p)) for p in root.rglob("*")}


def install(slot, wheel, *, external=False):
    slot.mkdir(parents=True, mode=0o700)
    venv = slot / "venv"
    python = venv / "bin/python"
    if external:
        run(PYTHON, "-m", "venv", "--without-pip", venv)
        assert b"No module named pip" in run(python, *PIP, "--version", fails=True)
        run(PYTHON, *PIP, "--python", python, *INSTALL, wheel)
    else:
        run(PYTHON, "-m", "venv", venv)
        run(python, *PIP, "--require-virtualenv", *INSTALL, wheel)
    version = run(python, "-I", "-c",
                  "import rices, importlib.metadata as m, pathlib, sys; "
                  "assert pathlib.Path(rices.__file__).is_relative_to(sys.prefix); "
                  "print(m.version('rices'))").decode().strip()
    assert wheel.name == f"rices-{version}-py3-none-any.whl"
    cli = venv / "bin/rices"
    assert run(cli, "--init", "bash") == (ROOT / "rices/integration.bash").read_bytes()
    (slot / "bin").mkdir()
    run("ln", "-sT", "--", cli, slot / "bin/rices")


def select(slot):
    os.environ["PATH"] = f"{slot}/bin:/usr/bin:/bin"
    assert bash('type -P rices').decode().strip() == str(slot / "bin/rices")
    assert b"usage:" in run("rices", "--help")


def register():
    for name, body, options in [("demo", COMMON, []), ("project", SHELL, ["--shell"])]:
        origin = Path("origin")
        origin.write_bytes(body)
        run("rices", "add", *options, name, origin)
        origin.unlink()


def exercise():
    assert run("rices", "list", "--long") == b"exec\tdemo\nshell\tproject\n"
    assert run("rices", "read", "demo") == COMMON
    assert run("rices", "read", "project") == SHELL
    assert run("rices", "demo", "a b") == b"a b"
    assert b"integration required" in run("rices", "project", fails=True)
    bash('''
        source <(rices --init bash)
        [[ $(type -t rices) == function ]]
        rices project
        [[ $VIRTUAL_ENV == "$HOME/project" ]]
        [[ $(command -v python) == "$HOME/project/bin/python" ]]
        python -c 'import sys, os; assert sys.prefix == os.environ["VIRTUAL_ENV"]'
        rices --help
    ''')
    assert Path("events").read_bytes() == b"exec\nshell\n"
    Path("events").unlink()


def test_cycle(home, wheels):
    base, new = wheels
    root = home / ".local/opt/rices"
    first, second, box = root / "host/a", root / "host/b", root / "ubuntu-1/a"
    for name in (".bashrc", ".profile", ".bash_profile", "personal"):
        Path(name).write_text("preserve")
    run(PYTHON, "-m", "venv", "--without-pip", "project")
    project = snapshot(home / "project")
    protected = snapshot(home)
    install(first, base)
    install(box, base, external=True)
    select(first)
    register()
    library = snapshot(home / "data")
    exercise()
    select(box)
    exercise()
    other = snapshot(box)
    select(first)
    previous = snapshot(first)
    install(second, new)
    assert snapshot(first) == previous
    bash('''
        source <(rices --init bash)
        source project/bin/activate
        export PATH="$1/bin:$PATH"
        hash -r
        [[ $(type -P rices) == "$1/bin/rices" ]]
        [[ $(command -v python) == "$HOME/project/bin/python" ]]
        rices demo upgraded
        rices project
    ''', second)
    assert Path("events").read_bytes() == b"exec\nshell\n"
    Path("events").unlink()
    select(second)
    exercise()
    assert snapshot(home / "data") == library
    for slot in (first, second):
        link = slot / "bin/rices"
        assert link.readlink() == slot / "venv/bin/rices"
        link.unlink()
        run(slot / "venv/bin/python", *PIP, "--require-virtualenv", "uninstall", "-y", "rices")
        assert not (slot / "venv/bin/rices").exists()
        assert b"No module named rices" in run(slot / "venv/bin/python", "-I", "-m",
                                               "rices", fails=True)
    assert not (second / "bin/rices").is_symlink()
    assert snapshot(home / "data") == library
    assert snapshot(box) == other
    select(box)
    exercise()
    fresh = root / "host/c"
    install(fresh, new)
    select(fresh)
    exercise()
    assert snapshot(home / "data") == library
    assert snapshot(box) == other
    assert snapshot(home / "project") == project
    assert protected.items() <= snapshot(home).items()
    assert set(home.iterdir()) == {home / p for p in
                                  (".bashrc", ".profile", ".bash_profile", "personal",
                                   "project", ".local", "data")}


def test_archive(home, wheels):
    for wheel, version in zip(wheels, (BASE, NEW), strict=True):
        with ZipFile(wheel) as archive:
            assert not any("private" in name for name in archive.namelist())
            metadata, = (name for name in archive.namelist() if name.endswith("/METADATA"))
            folder = metadata.removesuffix("METADATA")
            assert archive.read(folder + "licenses/LICENSE") == (ROOT / "LICENSE").read_bytes()
            assert archive.read(folder + "entry_points.txt").splitlines() == [
                b"[console_scripts]", b"rices = rices.__main__:main"]
            headers, description = archive.read(metadata).split(b"\n\n", 1)
            versions = [line for line in headers.splitlines() if line.startswith(b"Version:")]
            assert versions == [f"Version: {version}".encode()]
            if version == BASE and EXPECTED_RELEASE is not None:
                assert versions == [f"Version: {EXPECTED_RELEASE}".encode()], (
                    "Base wheel differs from RICES_EXPECTED_VERSION"
                )
            assert b"License-Expression: MIT" in headers.splitlines()
            assert b"License-File: LICENSE" in headers.splitlines()
            assert b"Requires-Python: >=3.11" in headers
            assert b"Operating System :: POSIX :: Linux" in headers
            assert description.strip() == (ROOT / "README.md").read_bytes().strip()
            deps = [line for line in headers.splitlines() if line.startswith(b"Requires-Dist:")]
            assert len(deps) == 2 and all(b'extra == "test"' in line for line in deps)


def test_resolution(home, wheels):
    slot = home / "host"
    install(slot, wheels[0], external=True)
    rival = home / "rices"
    rival.write_text("#!/bin/sh\necho rival\n")
    rival.chmod(0o700)
    bash('''
        PATH="$HOME:$PATH"
        rices
        [[ $(hash -t rices) == "$HOME/rices" ]]
        PATH="$HOME/host/bin:$PATH"
        hash -r
        rices --help
        source <(rices --init bash)
        PATH="$HOME:$PATH"
        [[ $(rices --help) == rival ]]
        PATH="$HOME/host/bin:$PATH"
        [[ $(rices --help) == usage:* ]]
    ''')
    for definition, check in [('alias rices=true', 'alias rices'),
                              ('rices(){ echo mine; }', '[[ $(rices) == mine ]]')]:
        body = f'{definition}\nif source <(host/bin/rices --init bash); then exit 1; fi\n{check}'
        result = subprocess.run(["bash", "--norc", "--noprofile", "-ec", body],
                                capture_output=True, timeout=10)
        assert result.returncode == 0 and b"conflict" in result.stderr
    assert b"File exists" in run("ln", "-sT", "--", slot / "venv/bin/rices", rival, fails=True)
    assert run(rival) == b"rival\n"


def test_recovery(home, wheels):
    base, new = wheels
    active = home / "active"
    install(active, base, external=True)
    select(active)
    register()
    library = snapshot(home / "data")
    original = snapshot(active)
    foreign = home / "foreign"
    foreign.mkdir()
    (foreign / "mine").write_text("preserve")
    with pytest.raises(FileExistsError):
        install(foreign, new)
    assert (foreign / "mine").read_text() == "preserve"
    link = home / "link"
    link.symlink_to(foreign)
    with pytest.raises(FileExistsError):
        install(link, new)
    if os.geteuid() != 0:
        foreign.chmod(0o500)
        try:
            with pytest.raises(PermissionError):
                install(foreign / "blocked", new)
        finally:
            foreign.chmod(0o700)

    # Interrupt after venv creation, before the candidate is selected.
    partial = home / "partial"
    proc = subprocess.run(["bash", "--noprofile", "--norc", "-ec",
                           '"$1" -m venv --without-pip partial; kill -TERM "$$"', "test", PYTHON],
                          timeout=30)
    assert proc.returncode == -15 and not (partial / "bin/rices").exists()
    pip = [PYTHON, *PIP, "--python", partial / "bin/python", *INSTALL]
    bad = home / new.name
    assert b"does not exist" in run(*pip, bad, fails=True)
    bad.write_bytes(b"invalid")
    assert b"invalid" in run(*pip, bad, fails=True).lower()
    # Force an incompatible Requires-Python in a disposable archive.
    with ZipFile(new) as src, ZipFile(bad, "w") as out:
        for name in src.namelist():
            data = src.read(name)
            if name.endswith("/METADATA"):
                data = data.replace(b"Requires-Python: >=3.11", b"Requires-Python: >=99")
            out.writestr(name, data)
    assert b"requires a different Python" in run(*pip, bad, fails=True)
    assert snapshot(active) == original
    assert snapshot(home / "data") == library
    assert not Path("events").exists()
    select(active)
    candidate = home / "candidate"
    install(candidate, new, external=True)
    resource, = (candidate / "venv/lib").glob("python*/site-packages/rices/integration.bash")
    resource.unlink()
    cli = candidate / "bin/rices"
    for unavailable in ("missing", "directory"):
        if unavailable == "directory":
            resource.mkdir()
        result = subprocess.run([cli, "--init", "bash"], capture_output=True, timeout=10)
        assert result.returncode == 1 and result.stdout == b"", result
        assert b"rices: cannot read installed integration.bash" in result.stderr
        assert b"install.sh check" in result.stderr
    assert b"usage:" in run(cli, "--help")
    assert run(cli, "read", "demo") == COMMON
    assert run(cli, "demo", "still works") == b"still works"
    assert Path("events").read_bytes() == b"exec\n"
    Path("events").unlink()
    assert b"rices: script not found" in run(cli, "read", "missing", fails=True)
    (candidate / "venv/bin/python").unlink()
    assert run(candidate / "bin/rices", "--help", fails=True)
    assert snapshot(active) == original
    assert snapshot(home / "data") == library
    select(active)
    assert run("rices", "read", "demo") == COMMON
    recovered = home / "recovered"
    install(recovered, base, external=True)
    select(recovered)
    assert run("rices", "read", "demo") == COMMON
    assert run("rices", "read", "project") == SHELL
    assert not Path("events").exists()
