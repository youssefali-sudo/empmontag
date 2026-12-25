# Building and releasing Empmontag

## Local package build

Requires Python 3.11+.

```bash
python -m pip install --upgrade build
python -m build
```

The build creates a wheel and source archive in `dist/`.

## GitHub Actions

The package workflow runs on pushes and pull requests to validate that the wheel and source archive can be built. Pushing a version tag such as `v0.2.0` creates a GitHub Release draft with both artifacts attached.

## Install from a built wheel

```bash
python -m pip install dist/empmontag-0.1.0-py3-none-any.whl
emp --version
emp run examples/hello.emp
emp check examples/hello.emp
emp repl
```

Do not upload this preview to a public package index until the project owner confirms the distribution license and package ownership. A successful build is not a production-readiness claim.


The build workflow is also run for pull requests so packaging regressions are caught before merge.
