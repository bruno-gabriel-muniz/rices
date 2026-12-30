"""Build from explicit inputs, inspect the archive and publish a new file locally."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ("__init__.py", "__main__.py", "bash.py", "content.py", "execution.py",
           "storage.py", "integration.bash")


def build(destination):
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory)
        (source / "rices").mkdir()
        for name in ("pyproject.toml", "README.md", *("rices/" + p for p in PACKAGE)):
            path = ROOT / name
            if path.is_symlink() or not path.is_file():
                raise SystemExit(f"Expected regular file: {name}")
            shutil.copyfile(path, source / name)

        version = tomllib.loads((source / "pyproject.toml").read_text("utf8"))["project"]["version"]
        subprocess.run([
            sys.executable, "-I", "-m", "pip", "--isolated", "wheel", "--no-index", "--no-deps",
            "--no-build-isolation", "--no-cache-dir", ".",
        ], cwd=source, env={**os.environ, "PIP_CONFIG_FILE": os.devnull,
                            "SOURCE_DATE_EPOCH": "1577836800"}, check=True)
        wheel = source / f"rices-{version}-py3-none-any.whl"
        expected = {f"rices/{name}" for name in PACKAGE}
        expected.update(f"rices-{version}.dist-info/{name}" for name in
                        ("METADATA", "WHEEL", "entry_points.txt", "top_level.txt", "RECORD"))
        with ZipFile(wheel) as archive:
            if sorted(archive.namelist()) != sorted(expected) or archive.testzip():
                raise SystemExit("Unexpected wheel contents")
            for name in PACKAGE:
                if archive.read("rices/" + name) != (source / "rices" / name).read_bytes():
                    raise SystemExit(f"Unexpected packaged bytes: {name}")

        destination.mkdir(parents=True, exist_ok=True)
        target = destination / wheel.name
        with target.open("xb") as output:
            output.write(wheel.read_bytes())
        print(f"{target.absolute()} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?", default=Path("dist"))
    build(parser.parse_args().destination)
