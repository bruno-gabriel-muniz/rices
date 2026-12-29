import io
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from rices import storage


@pytest.mark.parametrize("name", [
    "", " ", " a", "a ", "\ta", "a\nb", "a\x7fb", "a\x85b", "a/b", "a\\b",
    ".", "..", "-v", "add", "list", "read", "update", "remove", "\udcff",
])
def test_invalid_name(name, library):
    with pytest.raises(ValueError):
        storage.add(name, "missing")
    with pytest.raises(ValueError):
        storage.read(name, io.BytesIO())
    assert not library.exists()


def test_failed_write_never_publishes(monkeypatch, library):
    Path("source").write_bytes(b"original")
    storage.add("old", "source")

    def fail(source, copy):
        copy.write(b"partial")
        copy.flush()
        assert storage.names() == ["old"]
        raise OSError("disk full")

    monkeypatch.setattr(storage.shutil, "copyfileobj", fail)
    for name in ("new", "old"):
        with pytest.raises(OSError, match="disk full"):
            storage.add(name, "source")
    assert list(library.iterdir()) == [library / "old"]
    assert (library / "old").read_bytes() == b"original"


def test_concurrent_publication(library):
    def register(i):
        source = Path(str(i))
        source.write_bytes(bytes([i]) * 100000)
        try:
            storage.add("café" if i % 2 else "cafe\u0301", source)
        except FileExistsError:
            return None
        return source

    with ThreadPoolExecutor(8) as pool:
        winner, = filter(None, pool.map(register, range(8)))
    assert storage.names() == ["café"]
    assert (library / "café").read_bytes() == winner.read_bytes()


@pytest.mark.parametrize("level", [0, 1, 2])
def test_symlink_ancestor(library, level, tmp_path):
    target = tmp_path / "outside"
    target.mkdir()
    link = [library, library.parent, library.parents[1]][level]
    link.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    link.symlink_to(target)
    Path("source").touch()
    with pytest.raises(OSError):
        storage.add("new", "source")
    with pytest.raises(OSError):
        storage.names()
    with pytest.raises(OSError):
        storage.read("new", io.BytesIO())
    assert not list(target.iterdir())


def test_foreign_entries(library):
    Path("source").touch(mode=0o600)
    storage.add(".visible", "source")
    (library / "link").symlink_to(Path("source").absolute())
    os.link("source", library / "hard")
    os.mkfifo(library / "fifo")
    (library / "add").touch(mode=0o600)
    (library / "cafe\u0301").touch(mode=0o600)
    assert storage.names() == [".visible"]
    for name in ("hard", "link", "fifo"):
        with pytest.raises(OSError):
            storage.read(name, io.BytesIO())
        with pytest.raises(FileExistsError):
            storage.add(name, "source")
    assert Path("source").read_bytes() == b""


def test_legacy_library_is_untouched(library):
    library.parent.mkdir(parents=True, mode=0o700)
    library.mkdir(mode=0o700)
    legacy = library / "init"
    legacy.touch(mode=0o600)
    legacy.write_bytes(b"\0legacy")
    before = legacy.stat()
    assert storage.entries() == [("init", "exec")]
    with storage.select("init") as selected:
        assert selected.script.read() == b"\0legacy"
    assert not (library.parent / "shell").exists()
    Path("source").touch()
    storage.add("new", "source", shell=True)
    assert legacy.stat().st_ctime_ns == before.st_ctime_ns
    assert legacy.stat().st_ino == before.st_ino


def test_orphan_shell(library):
    library.parent.mkdir(parents=True, mode=0o700)
    (library.parent / "shell").mkdir(mode=0o700)
    Path("source").touch()
    for operation in (storage.names, lambda: storage.add("x", "source")):
        with pytest.raises(OSError, match="scripts/"):
            operation()
    assert not library.exists()


@pytest.mark.parametrize("kind", ["link", "permissions", "hardlink", "symlink", "mode"])
def test_unsafe_shell(library, kind):
    Path("source").touch()
    storage.add("x", "source", shell=True)
    shell = library.parent / "shell"
    entry = shell / "x"
    if kind == "link":
        shell.rename("moved")
        shell.symlink_to(Path("moved").absolute())
    elif kind == "permissions":
        shell.chmod(0o755)
    elif kind == "hardlink":
        os.link(entry, "alias")
    elif kind == "symlink":
        entry.unlink()
        entry.symlink_to(Path("source").absolute())
    else:
        entry.chmod(0o644)
    if kind in ("permissions", "link"):
        with pytest.raises(OSError):
            storage.names()
    else:
        assert storage.names() == []
    with pytest.raises(OSError):
        storage.read("x", io.BytesIO())
    with pytest.raises(OSError):
        storage.add("x", "source")
    assert not (library / "x").exists()


def test_cross_mode_publication(monkeypatch, library):
    from threading import Barrier

    ready = Barrier(2, timeout=10)
    copy = storage.shutil.copyfileobj

    def prepare(source, target):
        copy(source, target)
        ready.wait()
        assert storage.entries() == []
        ready.wait()

    def publish(shell):
        try:
            storage.add("café" if shell else "cafe\u0301", "source", shell=shell)
        except FileExistsError:
            return None
        return "shell" if shell else "exec"

    Path("source").write_bytes(b"echo ok")
    monkeypatch.setattr(storage.shutil, "copyfileobj", prepare)
    with ThreadPoolExecutor(2) as pool:
        winner, = filter(None, pool.map(publish, [False, True]))
    assert storage.entries() == [("café", winner)]


@pytest.mark.parametrize("shell", [False, True])
def test_mode_switch_during_update_and_confirmation(monkeypatch, shell):
    Path("source").write_bytes(b"old")
    storage.add("café", "source", shell=shell)
    Path("source").write_bytes(b"replacement")
    copy = storage.shutil.copyfileobj

    def replace_during_copy(source, target):
        copy(source, target)
        monkeypatch.setattr(storage.shutil, "copyfileobj", copy)
        with storage.select_for_removal("café") as (_, remove):
            remove()
        storage.add("café", "source", shell=not shell)

    monkeypatch.setattr(storage.shutil, "copyfileobj", replace_during_copy)
    with storage.select("cafe\u0301") as opened:
        with storage.select_for_removal("café") as (_, remove):
            with pytest.raises(OSError, match="changed"):
                storage.update("café", "source")
            with pytest.raises(OSError, match="changed"):
                remove()
        assert opened.name == "café"
        assert opened.mode == ("shell" if shell else "exec")
        assert opened.script.read() == b"old"
    assert storage.entries() == [("café", "exec" if shell else "shell")]


@pytest.mark.parametrize("body", [
    b"", b"if", b"#!/bin/bash", b"#!/usr/bin/bash\n", b"#!/usr/bin/env bash",
    b"#! /usr/bin/env\tbash  \n\xff", b"#!/bin/bash".ljust(255),
])
def test_shell_content(body, library):
    Path("source").write_bytes(body)
    storage.add("init", "source", shell=True)
    assert (library.parent / "shell/init").read_bytes() == body


@pytest.mark.parametrize("body", [
    b"#!/bin/sh", b"#!bash", b"#!/usr/bin/python3", b"#!/bin/bash -e",
    b"#!/usr/bin/bash -x", b"#!/usr/bin/env -S bash", b"#!/usr/bin/env bash -e",
    b"#!/bin/bash\r\n", b"#!/bin/bash".ljust(256), b"\0first", b"a\0b",
    b"last\0", b"#!/bin/bash\n" + b"x" * 100000 + b"\0",
])
def test_reject_invalid_prepared_bytes(body, library):
    Path("source").write_bytes(b"old")
    storage.add("old", "source", shell=True)
    Path("source").write_bytes(body)
    with pytest.raises(OSError):
        storage.add("new", "source", shell=True)
    with pytest.raises(OSError):
        storage.update("old", "source")
    assert storage.entries() == [("old", "shell")]
    assert (library.parent / "shell/old").read_bytes() == b"old"


def test_validate_actual_copy(monkeypatch):
    Path("source").write_bytes(b"valid")
    monkeypatch.setattr(storage.shutil, "copyfileobj", lambda src, dst: dst.write(b"\0"))
    with pytest.raises(OSError, match="NUL"):
        storage.add("bad", "source", shell=True)
    assert storage.names() == []


def test_shell_created_while_preparing_exec(monkeypatch):
    Path("source").touch()
    copy = storage.shutil.copyfileobj

    def publish_shell(source, target):
        copy(source, target)
        monkeypatch.setattr(storage.shutil, "copyfileobj", copy)
        storage.add("x", "source", shell=True)

    monkeypatch.setattr(storage.shutil, "copyfileobj", publish_shell)
    with pytest.raises(FileExistsError):
        storage.add("x", "source")
    assert storage.entries() == [("x", "shell")]


@pytest.mark.parametrize("failure", ["write", "replace"])
def test_shell_update_failure(monkeypatch, library, failure):
    Path("source").write_bytes(b"old")
    storage.add("x", "source", shell=True)
    Path("source").write_bytes(b"new")

    def fail(*args, **kwargs):
        raise KeyboardInterrupt

    if failure == "write":
        monkeypatch.setattr(storage.shutil, "copyfileobj", fail)
    else:
        monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(KeyboardInterrupt):
        storage.update("x", "source")
    entry = library.parent / "shell/x"
    assert list(entry.parent.iterdir()) == [entry]
    assert entry.read_bytes() == b"old"


def test_empty_root_does_not_create_anchor(library):
    library.parent.mkdir(parents=True, mode=0o700)
    assert storage.entries() == []
    assert not list(library.parent.iterdir())


def test_shell_disappears_during_creation(monkeypatch, library):
    Path("source").touch()
    mkdir = os.mkdir

    def disappear(name, *args, **kwargs):
        mkdir(name, *args, **kwargs)
        if name == "shell":
            os.rmdir(name, dir_fd=kwargs["dir_fd"])

    monkeypatch.setattr(os, "mkdir", disappear)
    with pytest.raises(OSError, match="storage directory changed"):
        storage.add("x", "source", shell=True)
    assert not list(library.iterdir())


def test_shell_replaced_during_preparation(monkeypatch, library):
    Path("source").touch()
    shell = library.parent / "shell"
    copy = storage.shutil.copyfileobj

    def move(source, target):
        copy(source, target)
        shell.rename("old")
        shell.mkdir(mode=0o700)

    monkeypatch.setattr(storage.shutil, "copyfileobj", move)
    with pytest.raises(OSError, match="storage directory changed"):
        storage.add("x", "source", shell=True)
    assert not list(shell.iterdir())
    assert not list(Path("old").iterdir())


@pytest.mark.parametrize("foreign", [False, True])
def test_failed_publication_preserves_foreign_links(monkeypatch, library, foreign):
    Path("source").write_bytes(b"old")
    storage.add("x", "source", shell=True)
    shell = library.parent / "shell"
    Path("source").write_bytes(b"new")
    link = os.link

    def fail(src, pending, **kwargs):
        if foreign:
            link("source", pending, **kwargs)
        raise OSError("publication failed")

    monkeypatch.setattr(os, "link", fail)
    with pytest.raises(OSError, match="publication failed"):
        storage.update("x", "source")
    assert (shell / "x").read_bytes() == b"old"
    leftovers = list(shell.glob("-update-*"))
    if foreign:
        assert len(leftovers) == 1 and leftovers[0].samefile("source")
    else:
        assert not leftovers


@pytest.mark.parametrize("operation", ["add", "update"])
def test_missing_proc_during_publication(monkeypatch, library, operation):
    Path("source").write_bytes(b"original")
    storage.add("old", "source")
    Path("source").write_bytes(b"replacement")

    def unavailable(path, *args, **kwargs):
        assert path.startswith("/proc/self/fd/")
        raise FileNotFoundError(path)

    monkeypatch.setattr(os, "link", unavailable)
    with pytest.raises(OSError, match="cannot publish.* /proc/self/fd"):
        if operation == "add":
            storage.add("new", "source")
        else:
            storage.update("old", "source")
    assert list(library.iterdir()) == [library / "old"]
    assert (library / "old").read_bytes() == b"original"
