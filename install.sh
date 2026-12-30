#!/bin/bash
set -eu
umask 077

usage() {
    cat <<'HELP'
Usage: bash install.sh install --env NAME --wheel FILE [--python PATH]
       bash install.sh check --env NAME [--python PATH]
       bash install.sh --help
NAME starts with a lowercase ASCII letter, then lowercase letters, digits or
hyphens (64 characters total). Use a trusted local Rices wheel.
PATH selects a Linux Python 3.11+ executable (default python3).
HELP
}

fail() { printf 'Installer: %s\n' "$*" >&2; exit 1; }

parse() {
    action=${1-}
    case $action in
        --help) [[ $# == 1 ]] || fail "Unexpected arguments"; usage; exit ;;
        install|check) shift ;;
        *) fail "Unknown or missing command. Try --help." ;;
    esac
    while (( $# )); do
        [[ -n ${2-} && $2 != -* ]] || fail "Expected a value for $1"
        case $1 in
            --env) [[ -z ${name-} ]] || fail "Duplicate --env"; name=$2 ;;
            --wheel) [[ -z ${wheel-} ]] || fail "Duplicate --wheel"; wheel=$2 ;;
            --python) [[ -z ${python-} ]] || fail "Duplicate --python"; python=$2 ;;
            *) fail "Unknown option: $1" ;;
        esac
        shift 2
    done
    local LC_ALL=C
    [[ ${name-} =~ ^[a-z][a-z0-9-]{0,63}$ ]] || fail "Invalid or missing --env"
    if [[ $action == install ]]; then
        [[ -n ${wheel-} ]] || fail "Expected --wheel"
        [[ $wheel == /* ]] || wheel=$PWD/$wheel
    else
        [[ -z ${wheel-} ]] || fail "Unexpected --wheel"
    fi
    [[ ${HOME-} == /* && $HOME != *:* && ! $HOME =~ [[:cntrl:]] ]] || fail "Invalid HOME"
}

helper() { "$python" -IBS "$support" "$@"; }

tools() {
    [[ $OSTYPE == linux* ]] || fail "Linux required"
    python=$(type -P -- "${python:-python3}") || fail "Python executable not found"
    [[ $python == /* ]] || python=$PWD/$python
    "$python" -IBS -c 'import sys; sys.exit(sys.version_info < (3,11) or sys.platform != "linux")' ||
        fail "Linux Python 3.11+ required"
    printf 'Linux, Python: %s ' "$python"
    "$python" -IB --version
    "$python" -IB -c 'import venv' || missing "venv unavailable"
    local tool help
    pip=()
    for tool in "$python" "$(type -P python3 || :)"; do
        [[ -n $tool ]] || continue
        if help=$("$tool" -IB -m pip --isolated --help 2>/dev/null) && [[ $help == *--python* ]]; then
            pip=("$tool" -IB -m pip --isolated --python)
            printf 'External pip: %s\n' "$tool"
            return
        fi
    done
    if "$python" -IB -m ensurepip --version; then
        printf 'Using bundled pip\n'
    else
        missing "Need pip with --python or ensurepip"
    fi
}

missing() {
    [[ $action == check ]] || fail "$1"
    printf 'Install/update warning: %s\n' "$1" >&2
}

validate() {
    local dir=$root/$1 version=$2
    "$dir/venv/bin/python" -IB -c '
import importlib.metadata as m, pathlib, sys, rices
base = pathlib.Path(sys.prefix)
dist = m.distribution("rices")
if (base != pathlib.Path(sys.argv[1]) or sys.version_info < (3,11)
    or not pathlib.Path(rices.__file__).resolve().is_relative_to(base)
    or dist.version != sys.argv[2]
    or [e.value for e in dist.entry_points if e.group == "console_scripts"
        and e.name == "rices"] != ["rices.__main__:main"]):
    sys.exit("Invalid installed Rices package or entry point")
resource = pathlib.Path(rices.__file__).with_name("integration.bash")
if not resource.read_bytes().strip():
    sys.exit("Empty integration.bash")
print("Installed Python:", sys.version.split()[0], sys.executable)
' "$dir/venv" "$version" || return 1
    "$dir/bin/rices" --help >/dev/null || return 1
    "$dir/bin/rices" --init bash >/dev/null || return 1
    printf 'Verified Rices %s (%s), CLI and integration.bash\n' "$version" "$1"
}

candidate() {
    local id dir target
    id=$(helper new "$root")
    dir=$root/$id
    printf 'Preparing %s\n' "$dir"
    target=$dir/venv/bin/python
    if (( ${#pip[@]} )); then
        "$python" -IB -m venv --without-pip "$dir/venv"
        pip+=("$target")
    else
        "$python" -IB -m venv "$dir/venv"
        pip=("$target" -IB -m pip --isolated --require-virtualenv)
    fi
    "${pip[@]}" install --no-index --no-deps --no-cache-dir --no-compile "$wheel"
    [[ $(helper wheel "$wheel") == "$archive" ]] || fail "Wheel changed"
    [[ -x $dir/venv/bin/rices ]] || fail "Missing Rices entry point"
    mkdir -- "$dir/bin"
    printf '#!/bin/bash\nexec %q -IB %q "$@"\n' "$target" "$dir/venv/bin/rices" > "$dir/bin/rices"
    chmod 700 "$dir/bin/rices"
    validate "$id" "$version" || fail "Candidate validation failed"
    helper publish "$root" "$id" "$version" "$sha" "$active"
}

instructions() {
    printf 'Select in your current shell (the installer cannot change it):\n'
    printf 'export PATH="$HOME/.local/opt/rices/%s/current/bin:$PATH"\n' "$name"
    printf 'hash -r\ntype -a rices\nOptional in a clean Bash:\nsource <(rices --init bash)\n'
}

diagnose() {
    local found
    found=$(type -P rices || :)
    printf 'PATH executable: %s\nIn your shell: type -a rices; type -P rices; hash -r\n' "${found:-not found}"
    [[ -n $found && $found -ef $root/current/bin/rices ]] || printf 'PATH does not select this release\n'
    [[ -d /proc/self/fd && -x /proc/self/fd ]] || printf 'Warning: /proc/self/fd unavailable for publication and Bash\n'
    for tool in /usr/bin/mktemp /usr/bin/unlink; do
        [[ -x $tool && -f $tool ]] || printf 'Optional Bash warning: missing %s\n' "$tool"
    done
    [[ -d /tmp && -k /tmp && -w /tmp && -x /tmp ]] || printf 'Optional Bash warning: need writable sticky /tmp\n'
}

unset name wheel python
parse "$@"
support=$(dirname -- "${BASH_SOURCE[0]}")/scripts/installer.py
[[ $support == /* ]] || support=$PWD/$support
export PIP_CONFIG_FILE=/dev/null
tools
if [[ $action == install ]]; then
    archive=$(helper wheel "$wheel")
    read -r version sha <<< "$archive"
fi
parent=$(helper prepare "$HOME" "$action")
root=$parent/$name
printf 'Installation: %s\n' "$root"
exec 9<"$parent"
helper lock "$parent" "$action"
active=$(helper current "$root" "$action")
[[ $action != check ]] || diagnose
cd /
if [[ -n $active ]]; then
    record=$(helper verify "$root" "$active")
    read -r installed fingerprint previous <<< "$record"
    validate "$active" "$installed" || fail "Invalid current release"
    if [[ $action == check ]]; then
        printf 'No previous release\n'
        exit 0
    fi
    [[ $fingerprint == "$sha" ]] || fail "Already installed. Use update."
    printf 'Already installed\n'
else
    candidate
fi
instructions
