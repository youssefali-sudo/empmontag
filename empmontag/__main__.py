"""Empmontag command-line interface."""
import argparse
import sys
from pathlib import Path

from . import __version__
from .interpreter import Interpreter, run
from .lexer import LexError
from .parser import ParseError, parse
from .interpreter import RuntimeErrorEmp

def _read_source(path):
    file_path = Path(path)
    if file_path.suffix != ".emp":
        raise ValueError("source files must use the .emp extension")
    return file_path.read_text(encoding="utf-8")

def _run_file(path):
    run(_read_source(path))
    return 0

def _check_file(path):
    parse(_read_source(path))
    print(f"OK: {path}")
    return 0

def _repl():
    engine = Interpreter()
    print(f"Empmontag {__version__} interactive shell")
    print("Enter an expression or statement. Type :quit to exit.")
    buffer = []
    depth = 0
    while True:
        try:
            line = input("... " if buffer else "emp> ")
        except EOFError:
            print()
            return 0
        if not buffer and line.strip() in (":quit", ":q", "exit()"):
            return 0
        if not buffer and not line.strip():
            continue
        buffer.append(line)
        # A lightweight continuation prompt for brace-delimited blocks.
        depth += line.count("{") - line.count("}")
        if depth > 0:
            continue
        source = "\n".join(buffer)
        buffer, depth = [], 0
        try:
            engine.run(source)
        except (LexError, ParseError, RuntimeErrorEmp) as exc:
            print(f"Empmontag error: {exc}", file=sys.stderr)

def main(argv=None):
    cli = argparse.ArgumentParser(prog="emp", description="Empmontag language runtime")
    cli.add_argument("--version", action="version", version=f"Empmontag {__version__}")
    sub = cli.add_subparsers(dest="command", required=True)
    runner = sub.add_parser("run", help="execute an .emp source file")
    runner.add_argument("file")
    checker = sub.add_parser("check", help="parse and validate an .emp source file")
    checker.add_argument("file")
    sub.add_parser("repl", help="start the interactive shell")
    args = cli.parse_args(argv)
    try:
        if args.command == "run":
            return _run_file(args.file)
        if args.command == "check":
            return _check_file(args.file)
        if args.command == "repl":
            return _repl()
    except (OSError, UnicodeError, ValueError, LexError, ParseError, RuntimeErrorEmp) as exc:
        print(f"Empmontag error: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
