---
title: "Install Rosettes with pip, uv or a source checkout"
description: "Choose an installation method for a Python project or set up a local checkout for development."
draft: false
weight: 10
lang: en
type: doc
tags:
- installation
keywords:
- install
- pip
- uv
- python 3.14
icon: download
nav_title: "Installation"
---

# Install Rosettes with pip, uv or a source checkout

## Requirements

Run `python --version` in your project environment. Rosettes requires Python 3.14 or later and has no runtime dependencies.

## Install

For pip, use the interpreter that runs your project.

```bash
python -m pip install rosettes
```

For a uv project, run `uv add rosettes`. Use `uv run python` for the examples.

To work on Rosettes itself, install a checkout. The main branch can include
changes since the [latest release](https://pypi.org/project/rosettes/).

```bash
git clone https://github.com/lbliii/rosettes.git
cd rosettes
python -m pip install -e .
```

## Verify Installation

```bash
python -c "import rosettes; print(rosettes.__version__)"
```

If the import fails, run `python -m pip show rosettes` in the same environment.

## Python 3.14t (Free-Threading)

The standard interpreter runs all the examples. To compare CPU-bound batches
with the GIL disabled, use a separate environment.

:::{steps}
:::{step} Build or install Python 3.14 with `--disable-gil`

If you have `python3.14t`, run `python3.14t -m venv .venv-ft`.
Activate that environment before continuing.

:::{/step}
:::{step} Install Rosettes normally

Run `python -m pip install rosettes`, then check the interpreter.
`False` means the GIL is off.

```bash
python -c "import rosettes, sys; print(sys._is_gil_enabled())"
```

:::{/step}
:::{step} Use highlight_many() for true parallelism

Compare [a batch of eight or more blocks](../../highlighting/parallel/)
with a loop on the same input. [Measure the time](../../about/performance/)
before changing your build.

:::{/step}
:::{/steps}

## Next Steps

[Make your first page](../quickstart/) · [Thread safety](../../about/thread-safety/)
