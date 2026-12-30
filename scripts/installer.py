"""Private filesystem and wheel operations for install.sh (Linux, Python 3.11+)."""

from email.parser import BytesParser
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from zipfile import BadZipFile, ZipFile

UID = os.geteuid()
SLOT = r"release-[a-z0-9_]{8}"
# Match the product notice even when installing outside a checkout.
LICENSE_SHA256 = "bb508ded03dd9c99bd8df0d58da6d25c2b2088947289378e9457f5e02790c3c7"
MARK = ".rices-v1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(path, kind, private=False):
    info = path.lstat()
    require(info.st_uid == UID and kind(info.st_mode), f"Unsafe owner or type: {path}")
    if kind != stat.S_ISLNK:
        require(not info.st_mode & (0o077 if private else 0o022), f"Unsafe permissions: {path}")
    if kind != stat.S_ISDIR:
        require(info.st_nlink == 1, f"Unexpected hard link: {path}")
    return info


def prepare(home, create):
    path = Path(home).resolve(strict=True)
    require(path.is_absolute() and ":" not in str(path) and str(path).isprintable(),
            "Unsupported HOME path")
    inspect(path, stat.S_ISDIR)
    data = Path(os.environ.get("XDG_DATA_HOME", ""))
    if data.is_absolute():
        library = (data / "rices").resolve()
        parent = path / ".local/opt/rices"
        require(not (library.is_relative_to(parent) or parent.is_relative_to(library)),
                "Installation and script library paths overlap")
    for name in (".local", "opt", "rices"):
        path /= name
        if create:
            path.mkdir(exist_ok=True, mode=0o700)
        inspect(path, stat.S_ISDIR)
    print(path)


def lock(parent, shared):
    info = inspect(parent, stat.S_ISDIR)
    require(os.path.samestat(info, os.fstat(9)), "Installation parent changed")
    try:
        fcntl.flock(9, (fcntl.LOCK_SH if shared else fcntl.LOCK_EX) | fcntl.LOCK_NB)
    except BlockingIOError:
        raise ValueError("Installer busy. Retry later.") from None


def identity(path):
    info = inspect(path, stat.S_ISDIR, True)
    return [str(path), info.st_dev, info.st_ino]


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, sort_keys=True)


def read(path):
    inspect(path, stat.S_ISREG, True)
    return json.loads(path.read_bytes())


def current(root, create=False):
    if create and not os.path.lexists(root):
        root.mkdir(mode=0o700)
        write(root / MARK, identity(root))
        return ""
    require(identity(root) == read(root / MARK), f"Unmanaged installation: {root}")
    link = root / "current"
    if create and not os.path.lexists(link):
        return ""
    inspect(link, stat.S_ISLNK)
    name = os.readlink(link)
    require(re.fullmatch(SLOT, name), "Invalid current link")
    return name


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def wheel(path):
    require(path.is_file(), f"Missing wheel: {path}")
    match = re.fullmatch(r"rices-([0-9][a-zA-Z0-9.+!]*)-py3-none-any\.whl", path.name)
    require(match, "Expected a local rices py3-none-any wheel")
    version = match[1]
    with ZipFile(path) as archive:
        folder = f"rices-{version}.dist-info/"
        names = archive.namelist()
        expected = {"rices/" + name for name in (
            "__init__.py", "__main__.py", "bash.py", "content.py", "execution.py",
            "storage.py", "integration.bash")}
        expected.update(folder + name for name in (
            "METADATA", "WHEEL", "entry_points.txt", "top_level.txt", "RECORD"))
        license_path = folder + "licenses/LICENSE"
        if license_path in names:
            expected.add(license_path)
        require(sorted(names) == sorted(expected), "Unexpected wheel contents")
        meta = BytesParser().parsebytes(archive.read(folder + "METADATA"))
        require(meta.get_all("Name") == ["rices"] and meta.get_all("Version") == [version],
                "Wrong wheel package name or version")
        require("License" not in meta, "Unexpected legacy License header")
        if license_path in names:
            require(meta.get_all("Metadata-Version") == ["2.4"]
                    and meta.get_all("License-Expression") == ["MIT"]
                    and meta.get_all("License-File") == ["LICENSE"]
                    and hashlib.sha256(archive.read(license_path)).hexdigest() == LICENSE_SHA256,
                    "Invalid MIT license or metadata")
        else:
            require("License-Expression" not in meta and "License-File" not in meta,
                    "Missing wheel license")
        require(archive.read(folder + "entry_points.txt").splitlines() ==
                [b"[console_scripts]", b"rices = rices.__main__:main"], "Invalid entry point")
        require(archive.testzip() is None, "Damaged wheel")
    print(version, digest(path))


def inventory(slot):
    result = {}

    def visit(directory):
        for path in directory.iterdir():
            if path == slot / MARK:
                continue
            mode = path.lstat().st_mode
            if stat.S_ISDIR(mode):
                kind = stat.S_ISDIR
            elif stat.S_ISLNK(mode):
                kind = stat.S_ISLNK
            else:
                kind = stat.S_ISREG
            info = inspect(path, kind)
            require(info.st_dev == slot.stat().st_dev, f"Unexpected mount: {path}")
            content = None
            if kind == stat.S_ISDIR:
                visit(path)
            elif kind == stat.S_ISLNK:
                content = os.readlink(path)
            else:
                content = digest(path)
            result[str(path.relative_to(slot))] = [info.st_ino, mode, content]

    visit(slot)
    return result


def release(root, name, diagnostic=False):
    require(re.fullmatch(SLOT, name), "Invalid release name")
    slot = root / name
    key = identity(slot)
    record = read(slot / MARK)
    require(record["id"] == key and record["root"] == identity(root), "Wrong release identity")
    actual = inventory(slot)
    expected = record["files"]
    complete = expected == actual
    if diagnostic and not complete:
        expected = {entry: value for entry, value in expected.items()
                    if not (entry.endswith("/site-packages/rices/integration.bash")
                            and entry not in actual)}
    require(expected == actual, f"Unknown, missing or modified files in {slot}")
    return record, complete


def publish(root, name, version, sha, old):
    slot = root / name
    record = dict(id=identity(slot), root=identity(root), version=version,
                  sha=sha, previous=old, files=inventory(slot))
    write(slot / MARK, record)
    select(root, name, old)


def select(root, name, old):
    release(root, name)
    require(current(root, create=not old) == old, "Selection changed")
    link = root / "current"
    if not old:
        link.symlink_to(name)
        return
    pending = root / (".next-" + name)
    pending.symlink_to(name)
    try:
        pending.replace(link)
    except OSError:
        pending.unlink()
        raise


def removal_plan(root):
    active = current(root)
    plan = {}
    for path in sorted(root.iterdir()):
        if path.name in (MARK, "current"):
            continue
        require(re.fullmatch(SLOT, path.name), f"Unknown file or directory: {path}")
        plan[path.name], _ = release(root, path.name)
    require(active in plan, "Missing active release")
    token = hashlib.sha256(json.dumps([active, plan], sort_keys=True).encode()).hexdigest()
    return active, plan, token


def removal(root, confirmation=None):
    active, plan, token = removal_plan(root)
    if confirmation is None:
        for name, record in plan.items():
            label = "current" if name == active else "retained"
            print(name, record["version"], label, file=sys.stderr)
        print(token)
        return
    require(confirmation == token, "Installation changed during confirmation. Cancelled.")
    (root / "current").unlink()
    for name, record in plan.items():
        slot = root / name
        # Only paths from the freshly compared inventory, children before parents.
        for relative in sorted(record["files"], reverse=True):
            path = slot / relative
            if stat.S_ISDIR(record["files"][relative][1]):
                path.rmdir()
            else:
                path.unlink()
        (slot / MARK).unlink()
        slot.rmdir()
    (root / MARK).unlink()
    root.rmdir()


def main(action, path, *args):
    if action == "prepare":
        prepare(path, args[0] == "install")
        return
    path = Path(path)
    if action == "lock":
        lock(path, args[0] == "check")
    elif action == "wheel":
        wheel(path)
    elif action == "current":
        print(current(path, args[0] == "install"))
    elif action == "new":
        print(Path(tempfile.mkdtemp(prefix="release-", dir=path)).name)
    elif action == "verify":
        record, complete = release(path, args[0], args[1:] == ("check",))
        print("complete" if complete else "missing-bash",
              record["version"], record["sha"], record["previous"])
    elif action == "remove":
        removal(path, *args)
    elif action == "select":
        select(path, *args)
    elif action == "publish":
        publish(path, *args)
    else:
        raise ValueError("Unknown installer operation")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, ValueError, KeyError, TypeError, BadZipFile) as error:
        sys.exit(f"Installer: {error}")
