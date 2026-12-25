"""Empmontag command-line runner."""
import argparse
import sys
from pathlib import Path
from .interpreter import run, RuntimeErrorEmp
from .lexer import LexError
from .parser import ParseError

def main():
    cli = argparse.ArgumentParser(prog="emp", description="Empmontag language runtime")
    sub = cli.add_subparsers(dest="command", required=True)
    command = sub.add_parser("run", help="execute an .emp source file")
    command.add_argument("file")
    args = cli.parse_args()
    path = Path(args.file)
    if path.suffix != ".emp": cli.error("source files must use the .emp extension")
    try:
        run(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, LexError, ParseError, RuntimeErrorEmp) as exc:
        print(f"Empmontag error: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__": raise SystemExit(main())
