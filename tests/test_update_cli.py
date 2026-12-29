import os
import stat
from pathlib import Path

import pytest

from test_cli import cli


@pytest.fixture
def source():
    path = Path("original")
    path.write_bytes(b"printf 'original\\n'\n")
    cli("add", "café quente", path)
    return path


def test_update_exact_bytes(source, library):
    source.unlink()
    replacement = Path("replacement")
    content = b"touch ran\n#" + bytes(range(256))
    replacement.write_bytes(content)
    replacement.chmod(0o755)
    for _ in range(2):
        cli("update", "cafe\u0301 quente", replacement)
        assert cli("read", "café quente") == content
        assert cli("list") == "café quente\n".encode()
    assert replacement.read_bytes() == content
    assert stat.S_IMODE(replacement.stat().st_mode) == 0o755
    assert stat.S_IMODE((library / "café quente").stat().st_mode) == 0o600
    assert list(library.iterdir()) == [library / "café quente"]
    assert not Path("ran").exists()


def test_update_errors(source, library):
    Path("link").symlink_to(source)
    os.mkfifo("fifo")
    for origin in ("missing", ".", "link", "fifo"):
        cli("update", "café quente", origin, code=1)
    cli("update", "../outside", source, code=2)
    cli("update", "unknown", source, code=1)
    assert cli("read", "café quente") == source.read_bytes()
    assert list(library.iterdir()) == [library / "café quente"]


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses file mode checks")
def test_update_unreadable_source(source):
    Path("unreadable").touch(mode=0)
    cli("update", "café quente", "unreadable", code=1)
    assert cli("read", "café quente") == source.read_bytes()


@pytest.mark.parametrize("phase", ["copy", "publish"])
def test_failed_update_preserves_original(phase, monkeypatch, source, library):
    from rices import storage

    def fail_copy(original, copy):
        copy.write(b"partial")
        copy.flush()
        assert storage.names() == ["café quente"]
        raise OSError("injected failure")

    def fail_publish(pending, name, **kwargs):
        assert (library / pending).read_bytes() == source.read_bytes()
        with pytest.raises(ValueError):
            storage.normalize(pending)
        raise OSError("injected failure")

    original = source.read_bytes()
    source.write_bytes(b"new bytes")
    if phase == "copy":
        monkeypatch.setattr(storage.shutil, "copyfileobj", fail_copy)
    else:
        monkeypatch.setattr(storage.os, "replace", fail_publish)
    with pytest.raises(OSError, match="injected failure"):
        storage.update("café quente", source)
    assert (library / "café quente").read_bytes() == original
    assert list(library.iterdir()) == [library / "café quente"]


def test_read_while_update_is_preparing(monkeypatch, source):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    from rices import storage

    started = Event()
    resume = Event()

    def pause_copy(original, copy):
        copy.write(original.read(1))
        copy.flush()
        started.set()
        assert resume.wait(10)
        copy.write(original.read())

    old = source.read_bytes()
    source.write_bytes(b"new bytes")
    monkeypatch.setattr(storage.shutil, "copyfileobj", pause_copy)
    with ThreadPoolExecutor() as pool:
        update = pool.submit(storage.update, "café quente", source)
        try:
            assert started.wait(10)
            assert cli("list") == "café quente\n".encode()
            assert cli("read", "café quente") == old
            with storage.open_script("café quente") as opened:
                resume.set()
                update.result(timeout=10)
                assert opened.read() == old
        finally:
            resume.set()
    assert cli("read", "café quente") == source.read_bytes()


def test_concurrent_updates(monkeypatch, source):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from rices import storage

    both_prepared = Barrier(2)

    def copy_together(original, copy):
        copy.write(original.read())
        both_prepared.wait(timeout=10)

    def update(path):
        try:
            storage.update("café quente", path)
        except OSError as error:
            assert "changed or disappeared" in str(error)
            return None
        return path

    other = Path("other")
    source.write_bytes(b"A" * 100000)
    other.write_bytes(b"B" * 100000)
    monkeypatch.setattr(storage.shutil, "copyfileobj", copy_together)
    with ThreadPoolExecutor(2) as pool:
        winner, = filter(None, pool.map(update, (source, other)))
    assert cli("read", "café quente") == winner.read_bytes()


def test_interruption_during_link_cleans_temporary_copy(monkeypatch, source, library):
    from rices import storage

    original = source.read_bytes()
    source.write_bytes(b"replacement")
    link = storage.os.link

    def link_then_interrupt(*args, **kwargs):
        link(*args, **kwargs)
        raise KeyboardInterrupt

    monkeypatch.setattr(storage.os, "link", link_then_interrupt)
    with pytest.raises(KeyboardInterrupt):
        storage.update("café quente", source)
    assert (library / "café quente").read_bytes() == original
    assert list(library.iterdir()) == [library / "café quente"]
