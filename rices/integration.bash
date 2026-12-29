# Bash v1. Keep installation in a single compound command.
{
    if builtin alias rices &>/dev/null || builtin declare -F __rices_v1_install >/dev/null; then
        builtin printf '%s\n' 'rices: name conflict. Load in a clean Bash.' >&2
        return 1
    fi

    function __rices_v1_install {
        function __rices_v1_temp {
            local __rices_v1_path || return 1
            umask 077
            __rices_v1_path=$(/usr/bin/mktemp /tmp/rices.XXXXXXXXXX) || return 1
            [[ $__rices_v1_path == /tmp/rices.?????????? && ${__rices_v1_path#/tmp/rices.} != */* ]] ||
                return 1
            builtin printf '%s' "$__rices_v1_path"
        }

        function __rices_v1_kind {
            local __rices_v1_tag || return 1
            # NUL delimiter makes an embedded NUL fail the literal comparison.
            IFS= builtin read -r -d '' -n 2 -u 9 __rices_v1_tag || return 1
            [ "$__rices_v1_tag" = $'C\n' ] && return 0
            [ "$__rices_v1_tag" = '#r' ] || return 1
            IFS= builtin read -r -d '' -n 8 -u 9 __rices_v1_tag || return 1
            [ "$__rices_v1_tag" = $'ices-v1\n' ] || return 1
            return 3
        }

        function __rices_v1_run {
            if [ -z "$1" ]; then
                builtin printf '%s\n' 'rices: cannot create temporary file in /tmp. Try command rices NAME for exec.' >&2
                return 1
            fi
            if ! exec 9<"$1" || ! /usr/bin/unlink "$1"; then
                /usr/bin/unlink "$1"
                builtin printf '%s\n' 'rices: cannot open or unlink private Bash channel' >&2
                return 1
            fi
            shift
            command rices --_bash-v1 "$@" 8>>/proc/self/fd/9 9<&- || return "$?"
            __rices_v1_kind || case $? in
                3) shift; builtin source /proc/self/fd/9 ;;
                *) builtin printf '%s\n' 'rices: invalid Bash v1 header' >&2; return 1 ;;
            esac
        }

        function rices {
            if (( ! $# )) || [[ $1 == -* ]] ||
                [ "$1" = add ] || [ "$1" = list ] || [ "$1" = read ] ||
                [ "$1" = update ] || [ "$1" = remove ]; then
                command rices "$@"
            elif [[ ! -x /usr/bin/mktemp || ! -x /usr/bin/unlink || ! -k /tmp ]]; then
                builtin printf '%s\n' 'rices: need /usr/bin/mktemp, /usr/bin/unlink and sticky /tmp. Try command rices NAME for exec.' >&2
                return 1
            else
                # Scope the saved descriptor to this frame, even for nested calls.
                __rices_v1_run "$(__rices_v1_temp)" "$@" 9<&-
            fi
        }
    }

    if builtin declare -F rices >/dev/null || builtin declare -F __rices_v1_run >/dev/null ||
        builtin declare -F __rices_v1_kind >/dev/null || builtin declare -F __rices_v1_temp >/dev/null; then
        if [ "$(builtin declare -f rices __rices_v1_run __rices_v1_kind __rices_v1_temp)" != \
             "$(__rices_v1_install && builtin declare -f rices __rices_v1_run __rices_v1_kind __rices_v1_temp)" ]; then
            builtin unset -f __rices_v1_install
            builtin printf '%s\n' 'rices: conflicting function. Load in a clean Bash.' >&2
            return 1
        fi
    else
        __rices_v1_install
    fi
    builtin unset -f __rices_v1_install
}
