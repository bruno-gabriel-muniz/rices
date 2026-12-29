"""Check the caller after each return from the installed command."""

import subprocess
import sys
from pathlib import Path


def project_journey(home, cli):
    project = home / "Joker Task"
    project.mkdir()
    venv = project / "env"
    env = {
        "HOME": str(home), "XDG_DATA_HOME": str(home / "data"),
        "XDG_CONFIG_HOME": str(home / "config"), "XDG_CACHE_HOME": str(home / "cache"),
        "PATH": f"{cli.parent}:/usr/bin:/bin", "PROJECT": str(project),
    }
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", venv],
                   env=env, cwd=home, check=True, timeout=30)
    profiles = [home / name for name in (".bashrc", ".bash_profile", ".profile")]
    for profile in profiles:
        profile.write_text("exit 99\n")
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in profiles}
    (home / "child").write_text('''cd /
export CHILD=yes
unset VIRTUAL_ENV DEMO
echo child
''')
    (home / "jokertask.sh").write_text('''cd "$PROJECT" || return 1
source env/bin/activate || return 1
export DEMO=ok
hello() { echo hello; }
''')
    result = subprocess.run(
        ["/bin/bash", "--noprofile", "--norc", "-c", r'''
set -eu -o pipefail
start=$PWD
initial=$PATH
python_before=$(command -v python)
printf '%s\n' "$start" "$initial" "$python_before"
unchanged() {
    [ "$PWD" = "$start" ]
    [ "$PATH" = "$initial" ]
    [ "$(command -v python)" = "$python_before" ]
    [[ ! -v CHILD && ! -v VIRTUAL_ENV && ! -v DEMO ]]
    if declare -F hello; then exit 17; fi
}
active() {
    [ "$PWD" = "$PROJECT" ]
    [ "$VIRTUAL_ENV" = "$PROJECT/env" ]
    [ "$(command -v python)" = "$PROJECT/env/bin/python" ]
    [ "$DEMO" = ok ]
    [ "$(printenv DEMO)" = ok ]
    [ "$(type -t hello)" = function ]
    hello
    [[ ! -v CHILD ]]
}
rices add child child
rices add --shell jokertask ./jokertask.sh
rices child
unchanged
if rices jokertask >out 2>err; then exit 18; else [ "$?" = 1 ]; fi
[ ! -s out ]
grep -F 'source <(rices --init bash)' err >/dev/null
unchanged
source <(rices --init bash)
[ "$(type -t rices)" = function ]
rices jokertask
active
activated=$PATH
rices child
active
[ "$PATH" = "$activated" ]
deactivate
[[ ! -v VIRTUAL_ENV ]]
[ "$PATH" = "$initial" ]
[ "$(command -v python)" = "$python_before" ]
[ "$PWD" = "$PROJECT" ]
unset -f rices __rices_v1_run __rices_v1_kind __rices_v1_temp
[ "$(type -t rices)" = file ]
'''], env=env, cwd=home, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result
    assert result.stderr == ""
    assert result.stdout.splitlines() == [
        str(home), env["PATH"], str(cli.parent / "python"), "child", "hello", "child", "hello",
    ]
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in profiles} == before


def test_installed_project(tmp_path):
    project_journey(tmp_path, Path(sys.executable).with_name("rices"))
