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
