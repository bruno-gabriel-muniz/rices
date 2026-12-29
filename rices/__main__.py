"""Command-line interface for the Rices library."""

import argparse
import os
import sys

from . import bash, execution, storage


def _confirm_removal(name: str) -> int:
    with storage.select_for_removal(name) as (selected, remove):
        label = "shell script " if selected.mode == "shell" else ""
        print(
            f"Permanently remove {label}{selected.name!r}?\n"
            "This action cannot be undone. [y/N]",
            file=sys.stderr, flush=True,
        )
        try:
            reply = sys.stdin.readline()
        except UnicodeError as error:
            raise OSError("invalid removal response") from error
        if not reply.endswith("\n"):
            raise OSError("unexpected end of input during confirmation")
        reply = reply.strip().lower()
        if reply in {"y", "yes"}:
            remove()
        elif reply in {"", "n", "no"}:
            print("rices: removal cancelled", file=sys.stderr)
        else:
            raise OSError("invalid removal response")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="rices", description="Manage private script copies.",
        epilog="Run: rices NAME [ARG ...]. Enable persistent scripts: source <(rices --init bash)",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", allow_abbrev=False, help="store an independent copy")
    add.add_argument("--shell", action="store_true",
                     help="store a persistent Bash script for the current shell")
    add.add_argument("name")
    add.add_argument("file")
    listing = commands.add_parser("list", allow_abbrev=False, help="list stored script names")
    listing.add_argument("--long", action="store_true", help="show mode and name separated by TAB")
    read = commands.add_parser("read", help="write a stored script to stdout")
    read.add_argument("name")
    update = commands.add_parser("update", help="replace a stored copy")
    update.add_argument("name")
    update.add_argument("file")
    remove = commands.add_parser("remove", help="remove a stored copy after confirmation")
    remove.add_argument("name")
    argv = sys.argv[1:]
    integrated = argv[:1] == ["--_bash-v1"]
    if integrated:
        argv = argv[1:]
    initialize = argv == ["--init", "bash"]
    script_call = bool(argv) and not argv[0].startswith("-") and argv[0] not in {
        "add", "list", "read", "update", "remove",
    }
    if integrated and not script_call:
        parser.error("expected a script name for Bash dispatch")
    if argv[:1] == ["--init"] and not initialize:
        parser.error("expected --init bash")
    args = None if script_call or initialize else parser.parse_args(argv)

    try:
        if initialize:
            sys.stdout.buffer.write(bash.definition())
            sys.stdout.buffer.flush()
            return 0
        if integrated:
            return bash.dispatch(argv[0], argv[1:])
        if args is None:
            return execution.run(argv[0], argv[1:])
        if args.command == "add":
            storage.add(args.name, args.file, shell=args.shell)
        elif args.command == "update":
            storage.update(args.name, args.file)
        elif args.command == "remove":
            return _confirm_removal(args.name)
        elif args.command == "list":
            for name, mode in storage.entries():
                line = f"{mode}\t{name}" if args.long else name
                sys.stdout.buffer.write(line.encode("utf-8") + b"\n")
        else:
            storage.read(args.name, sys.stdout.buffer)
        sys.stdout.buffer.flush()
        return 0
    except ValueError as error:
        parser.error(str(error))
    except FileExistsError:
        message = "script name already in use"
    except FileNotFoundError:
        message = "source file not found" if args and args.command == "add" else "script not found"
    except KeyboardInterrupt:
        print("rices: interrupted", file=sys.stderr)
        return 130
    except OSError as error:
        message = error.strerror or str(error)
        # Prevent a failed buffered write from being retried at interpreter exit.
        if args is not None or initialize:
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), sys.stdout.fileno())
    print(f"rices: {message}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
