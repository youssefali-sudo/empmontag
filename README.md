# Empmontag

**Empmontag** is an independent, general-purpose programming language project by EMP.

> Status: early development (0.1). The language core is experimental; it is not yet a production-ready compiler or a complete media-editing suite.

## Project principles

- General-purpose language, not an HTML dialect or a video-only scripting language.
- Source files use the `.emp` extension.
- Unicode strings are supported, including Arabic text.
- Local-first execution: programs run on the user's device; media processing is not delegated to a hosted server.
- Controlled source policy: the runtime implementation is maintained by EMP. This repository publishes the language specification and project documentation; runtime licensing and distribution terms will be stated separately before a stable release.

## Two delivery milestones

1. **Language foundation:** specification, lexer, parser, interpreter, CLI, examples and automated tests.
2. **Developer experience and media SDK:** Studio/playground, package and module system, diagnostics, and local media APIs. Media APIs will use local files and device-side processing; browser support depends on browser capabilities and codecs.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m empmontag run examples/hello.emp
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Example

```emp
let name = "Empmontag"
print("Hello, " + name)

fn add(a, b) {
    return a + b
}

print(add(20, 22))
```

## Studio preview

Open the [Empmontag Studio preview](studio/) to edit and run .emp programs in the browser and try local media preview/export. See [Studio notes](docs/STUDIO.md) for requirements and limitations.

## Documentation

- [Language specification](docs/SPECIFICATION.md)
- [Syntax guide](docs/SYNTAX.md)
- [Roadmap](ROADMAP.md)
- [Examples](examples/)

## Important scope note

The first runtime is a reference interpreter for the documented core. Preview 0.1 includes variables, constants, numbers, strings, booleans, arrays, indexing, arithmetic, comparisons, conditionals, while/for loops, functions, return, and starter built-ins. It does not claim full compatibility with every future Empmontag feature. The Studio, native media pipeline, Android/desktop packaging, and stable public SDK are milestone-two work.
