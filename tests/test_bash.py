"""Installed CLI in a clean Bash, with only synthetic scripts."""

import os
import pty
import select
import signal
import subprocess
import time
from pathlib import Path

import pytest

from test_modes_cli import CLI, invoke

BASH = ["/bin/bash", "--noprofile", "--norc"]
LOAD = 'source <(rices --init bash)\n'


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    for key in list(os.environ):
        if key.startswith(("BASH_FUNC_", "XDG_")) or key in {
            "BASH_ENV", "ENV", "PYTHONPATH", "VIRTUAL_ENV", "SHELLOPTS", "BASHOPTS",
            "CDPATH", "PROMPT_COMMAND", "PS1",
        }:
            monkeypatch.delenv(key)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("PATH", f"{CLI.parent}:/usr/bin:/bin")


def run(code, *args, data=b"", load=True):
    return subprocess.run(
        [*BASH, "-c", (LOAD if load else "") + code, "caller", *args],
        input=data, capture_output=True, timeout=15,
    )


def register(body, name="demo", shell=True):
    Path("script").write_bytes(body)
    invoke("add", *(["--shell"] if shell else []), name, "script")


def test_install_and_forward(library):
    source = invoke("--init", "bash").stdout
    assert not library.parent.exists()
    subprocess.run([*BASH, "-n"], input=source, check=True)
    Path("file").write_bytes(b'printf "%s" "$1"')
    result = run(r'''
set -eu -o pipefail
shopt -s nocasematch
before=$(declare -F)
source <(rices --init bash)
[ "$before" = "$(declare -F)" ]
[ "$(type -t rices)" = function ]
rices --init bash > definition
rices --help > help
rices add init file
rices init --help
rices add --shell LIST file
rices list --long
rices read LIST
echo 'echo new' >file
rices update LIST file
rices LIST
rices remove LIST <<<yes
rices list
[[ ! -e /proc/self/fd/8 && ! -e /proc/self/fd/9 ]]
''')
    assert result.returncode == 0, result.stderr
    assert result.stdout == b'--helpshell\tLIST\nexec\tinit\nprintf "%s" "$1"new\ninit\n'
    assert b"Permanently remove shell script" in result.stderr
    assert Path("definition").read_bytes() == source
    assert Path("help").read_bytes() == invoke("--help").stdout
    assert run("rices").returncode == 2


@pytest.mark.parametrize("name", ["rices", "__rices_v1_run", "__rices_v1_install"])
def test_collision(name):
    result = run(f'{name}() {{ echo original; }}\nsource <(command rices --init bash) || {name}', load=False)
    assert result.stdout == b"original\n"
    assert b"conflict" in result.stderr


@pytest.mark.parametrize("shell", [False, True])
def test_channels_arguments_and_status(shell):
    name = 'x $(touch ran) *'
    register(br'''IFS= read -r line
printf '#rices-v1\n%s\0' "$line"
printf '%s\0' "$@"
echo warning >&2
''' + (b"return " if shell else b"exit ") + b'"$1"', name, shell)
    args = ["", "a b", "x\ty", "--help", "-n", "*", "$(touch ran)", "';`touch ran`"]
    for status in (0, 1, 2, 7, 126, 127, 130):
        result = run('rices "$@"', name, str(status), *args, data=b"  a b  \n")
        assert result.returncode == status
        assert result.stderr == b"warning\n"
        assert result.stdout == b"#rices-v1\n  a b  \0" + b"".join(
            arg.encode() + b"\0" for arg in [str(status), *args])
        assert not Path("ran").exists()


def test_nested_scope_and_descriptors():
    register(b'''[[ $# == 0 ]] || return 8
export INNER=done
set -- changed
return 7''', "inner")
    register(b'''exec 6<&9
outer=/proc/self/fd/6
rices inner || [ "$?" = 7 ] || return 9
[ "$1" = "x y" ] || return 10
[ /proc/self/fd/9 -ef "$outer" ] || return 11
__rices_v1_tag=changed
__rices_v1_path=yes
set -- changed''')
    register(b'''for f in /proc/self/fd/*; do
    [[ $(readlink "$f") != *"/tmp/rices."* ]] || exit 12
done''', "child", False)
    result = run(r'''
set -eu -o pipefail
trap 'echo bye' EXIT
exec 8<<<eight 9<<<nine
call() { rices demo "x y"; }
call
exec 6<&-
rices child
rices missing || [ "$?" = 1 ]
read -r eight <&8
read -r nine <&9
printf '%s\n' "$eight" "$nine" "$INNER" "$__rices_v1_tag" "$__rices_v1_path" "$#" "$@"
''', "parent", "")
    assert result.returncode == 0, result.stderr
    assert result.stdout == b"eight\nnine\ndone\nchanged\nyes\n2\nparent\n\nbye\n"


@pytest.mark.parametrize(("body", "code"), [(b"exit 18", 18), (b"false\necho bad", 1)])
def test_errexit(body, code):
    register(body)
    result = run("set -e; rices demo; echo bad")
    assert (result.returncode, result.stdout, result.stderr) == (code, b"", b"")


def test_large_no_lf_and_readonly():
    register(b"# comment\n" * 160000 + b"echo end")
    assert run("rices demo").stdout == b"end\n"
    result = run("readonly __rices_v1_tag=bad; rices demo")
    assert result.returncode == 1 and not result.stdout
    assert b"readonly" in result.stderr


@pytest.mark.parametrize("content", [
    b"#!/bin/sh\n", b"#!/bin/bash -e\n", b"#!/bin/bash" + b" " * 245 + b"\n",
    b"touch ran\n#" + b"x" * 80000 + b"\0",
])
def test_revalidate(library, content):
    register(b"")
    (library.parent / "shell/demo").write_bytes(content + b"touch ran")
    result = run("rices demo")
    assert result.returncode == 1 and result.stderr
    assert not Path("ran").exists()


def test_conflict(library):
    register(b"touch ran")
    (library / "demo").touch(mode=0o600)
    result = run("rices demo")
    assert result.returncode == 1 and b"shell/" in result.stderr
    assert not Path("ran").exists()


def stub(body):
    Path("rices").write_text("#!/bin/bash\n" + body)
    Path("rices").chmod(0o700)


@pytest.mark.parametrize(("header", "status"), [
    ("#rices-v1", 0), ("#RICES-v1\\n", 0), ("#rices-v2\\n", 0),
    ("#rices-\\0v1\\n", 0), ("", 0), ("#rices-v1\\n", 1), ("#rices-v1\\n", 130),
])
def test_invalid_or_failed_delivery(header, status):
    stub(f"printf '{header}' >&8\n" + ("echo 'touch ran' >&8\n" if header.endswith("n") else "")
         + f"exit {status}")
    result = run('shopt -s nocasematch; PATH="$PWD:$PATH"; rices demo')
    assert result.returncode == (status or 1)
    if not status:
        assert b"header" in result.stderr
    assert not Path("ran").exists()


@pytest.mark.parametrize("fault", ["missing", "create", "open", "unlink"])
def test_preparation_errors(fault, tmp_path):
    register(b"touch ran")
    source = invoke("--init", "bash").stdout.decode().replace("/tmp/rices.", "./rices.")
    if fault == "missing":
        source = source.replace("/usr/bin/unlink", "/missing")
    elif fault == "create":
        source = source.replace("/usr/bin/mktemp", "/usr/bin/false")
    elif fault == "open":
        source = source.replace('9<"$1"', '9<"./missing"')
    else:
        source = source.replace('! /usr/bin/unlink', '! /usr/bin/false')
    result = run(source + "\nrices demo", load=False)
    assert result.returncode == 1 and b"rices:" in result.stderr
    assert not Path("ran").exists()
    assert not list(tmp_path.glob("rices.*"))


@pytest.mark.parametrize("stage", ["preparation", "exec", "shell"])
def test_ctrl_c(stage):
    register(b'''[[ -t 0 && -t 1 && -t 2 ]] || exit 8
printf 'ready:%s' go
read -r line
touch ran''', shell=stage != "exec")
    if stage == "preparation":
        stub("""printf '#rices-v1\\ntouch ran\\n' >&8
printf 'ready:%s' go
read -r line
""")
    pid, terminal = pty.fork()
    if pid == 0:
        os.execve(BASH[0], [*BASH, "-i"], {**os.environ, "PS1": "rices-ready> "})

    def until(token):
        start = time.monotonic()
        output = b""
        while token not in output:
            wait = max(0, 15 - (time.monotonic() - start))
            assert select.select([terminal], [], [], wait)[0], output
            output += os.read(terminal, 4096)
        return output

    try:
        os.write(terminal, LOAD.encode())
        if stage == "preparation":
            os.write(terminal, b'PATH="$PWD:$PATH"\n')
        os.write(terminal, b"rices demo\n")
        until(b"ready:go")
        os.write(terminal, b"\x03")
        # The terminal echoes ^C before Bash finishes flushing pending input.
        assert b"^C" in until(b"rices-ready> ")
        os.write(terminal, b"""printf 'status:%s done' "$?"\n""")
        assert b"status:130 done" in until(b"130 done")
        assert not Path("ran").exists()
    finally:
        os.close(terminal)
        os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)


def test_real_private_channel_and_unlinked_copy():
    register(b'''[[ ! -e /proc/self/fd/8 ]] || return 9
stat -Lc '%a %h' /proc/self/fd/9
rices child
''')
    register(b'''for fd in /proc/self/fd/*; do
    [[ $(readlink "$fd") != *"/tmp/rices."* ]] || exit 12
done''', "child", False)
    result = run('set -e; rices demo; [[ ! -e /proc/self/fd/9 ]]')
    assert (result.returncode, result.stdout, result.stderr) == (0, b"600 0\n", b"")


def test_no_channel_or_public_file():
    register(b"touch ran")
    for redirect in ("8>&-", "8>>control"):
        result = run("command rices --_bash-v1 demo " + redirect)
        assert result.returncode == 1 and result.stderr
        assert not Path("ran").exists()
    assert Path("control").read_bytes() == b""


def test_control_write_limit():
    register(b"touch ran\n#" + b"x" * 8192)
    # Limit only the transport. Restore the limit before coverage saves its data.
    Path("rices").write_text(f"""#!{CLI.parent}/python
import resource
from rices.__main__ import main
old = resource.getrlimit(resource.RLIMIT_FSIZE)
try:
    resource.setrlimit(resource.RLIMIT_FSIZE, (1024, old[1]))
    raise SystemExit(main())
finally:
    resource.setrlimit(resource.RLIMIT_FSIZE, old)
""")
    Path("rices").chmod(0o700)
    result = run('PATH="$PWD:$PATH"; rices demo')
    assert result.returncode == 1 and result.stderr
    assert not Path("ran").exists()


def test_missing_venv_leaves_earlier_changes():
    Path("project").mkdir()
    register(b'cd project || return 1\nsource env/bin/activate || return 7\nexport BAD=yes')
    result = run('rices demo; echo "$?" "$PWD" "${VIRTUAL_ENV-unset}" "${BAD-unset}"')
    assert b"env/bin/activate" in result.stderr
    assert result.stdout.decode() == f"7 {Path.cwd()}/project unset unset\n"
