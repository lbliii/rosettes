---
title: "Print syntax-highlighted code in a Python terminal"
description: "Use the terminal formatter to display source code with ANSI colors in a command-line application."
draft: false
weight: 20
lang: en
type: doc
tags:
- terminal
- ansi
- console
keywords:
- terminal formatter
- ansi colors
- console output
icon: terminal
nav_title: "Terminal Formatter"
---

# Print syntax-highlighted code in a Python terminal

Generates ANSI-colored text for display in terminal consoles.

## Usage

Use the `"terminal"` or `"ansi"` alias in the `highlight()` function:

```python
from rosettes import highlight

code = "def hello(): print('world')"
ansi = highlight(code, "python", formatter="terminal")

print(ansi)  # Displays colored output in your terminal
```

## Features

The formatter maps roles to ANSI escape sequences. The terminal chooses the
actual shades. [Check whether output is going to a terminal](/use-cases/terminal/)
before printing colors in a command-line tool.

## Color Mapping

The terminal formatter maps **Syntax Roles** to terminal colors:

| Role | Color |
|------|-------|
| Control Flow | Magenta |
| Declaration | Cyan |
| String | Green |
| Number | Yellow |
| Function | Blue |
| Comment | Gray |
| Error | Red |

## Thread-Safety

Like all Rosettes components, the `TerminalFormatter` is fully thread-safe and optimized for Python 3.14t free-threading. Each call uses only local state or immutable pre-computed tables.

---

## Next Steps

- [[docs/formatters/html|HTML Formatter]] — Output for web browsers
- [[docs/formatters/null|Null Formatter]] — Raw text output
