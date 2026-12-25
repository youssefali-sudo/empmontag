# Empmontag Roadmap

The work is split into two delivery milestones.

## Task 1 — Language foundation (0.1)

- [x] Define the initial language contract and .emp source format.
- [x] Implement tokenizer, parser, lexical scopes and interpreter.
- [x] Add variables, constants, expressions, functions, return, if/else and while.
- [x] Add CLI entry point and runnable examples.
- [x] Add initial automated runtime tests.
- [ ] Execute CI on GitHub Actions and fix platform-specific failures.
- [ ] Add richer diagnostics with source excerpts and line/column spans.

## Task 2 — Studio, standard library and media SDK

- [ ] Browser-based Empmontag Studio with editor, run console and local file import/export.
- [ ] Desktop/CLI packaging and Android-compatible distribution plan.
- [ ] Module/import system and package manifest.
- [ ] Lists, maps, iteration, for-loops, break/continue and expanded standard library.
- [ ] Media SDK design for local video/audio/image files.
- [ ] Device-side media processing adapters; no server-side media processing.
- [ ] Documentation, compatibility suite and release packaging.

## Release gate

Empmontag 0.1 is an experimental language core, not a complete general-purpose ecosystem. Do not label the project production-ready until tests, diagnostics, distribution, security review, and the compatibility suite pass.
