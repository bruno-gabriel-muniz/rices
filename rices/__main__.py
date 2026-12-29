"""Command-line interface for the Rices library."""

import argparse
import os
import sys

from . import execution, storage


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="rices", description="Manage private script copies.",
        epilog="Run a stored script with: rices NAME [ARG ...]",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="store an independent copy")
    add.add_argument("name")
    add.add_argument("file")
    commands.add_parser("list", help="list stored script names")
    read = commands.add_parser("read", help="write a stored script to stdout")
    read.add_argument("name")
    update = commands.add_parser("update", help="replace a stored copy")
    update.add_argument("name")
    update.add_argument("file")
    argv = sys.argv[1:]
    script_call = bool(argv) and not argv[0].startswith("-") and argv[0] not in {
        "add", "list", "read", "update",
    }
    args = None if script_call else parser.parse_args(argv)

    try:
        if args is None:
            return execution.run(argv[0], argv[1:])
        if args.command == "add":
            storage.add(args.name, args.file)
        elif args.command == "update":
            storage.update(args.name, args.file)
        elif args.command == "list":
            for name in storage.names():
                sys.stdout.buffer.write(name.encode("utf-8") + b"\n")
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
        if args is not None:
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), sys.stdout.fileno())
    print(f"rices: {message}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
