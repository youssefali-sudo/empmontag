# Empmontag Roadmap

## Task 1 — Language foundation (preview 0.1)
- [x] Define the language contract and .emp source format.
- [x] Implement tokenizer, parser, lexical scopes and interpreter.
- [x] Add variables, constants, expressions, functions, return, if/else and while.
- [x] Add arrays, indexing, for loops, and a starter standard library.
- [x] Add CLI entry point and runnable examples.
- [x] Add automated runtime tests and GitHub Actions checks.
- [ ] Improve source excerpts and structured line/column diagnostics.
- [ ] Add a REPL and expanded conformance/fuzz tests.

## Task 2 — Studio and media developer experience
- [x] Browser-based Studio editor, console, and local .emp import/export.
- [x] Run Empmontag in-browser through Pyodide; source execution stays in the browser.
- [x] Local media preview and experimental WebM clip export.
- [ ] Replace the prototype text area with a full editor and diagnostics.
- [ ] Build a multitrack timeline and more reliable media export pipeline.
- [ ] Add module/import system and package manifest.
- [ ] Add Windows/Linux packaging and Android-compatible distribution.
- [ ] Define media SDK interfaces for local video/audio/image files.
- [ ] Add device-side media adapters with explicit file permissions.

## Release gate

Empmontag remains an experimental preview, not a production-ready general-purpose ecosystem. Do not label it stable until compatibility tests, diagnostics, distribution, security review, and runtime packaging are complete. Studio media export is experimental and depends on browser codecs.
