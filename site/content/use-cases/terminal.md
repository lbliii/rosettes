---
title: Bring code samples to the terminal.
description: Print syntax-aware examples in a command-line tutorial while keeping
  a clean source string for copying.
layout: page
type: doc
weight: 12
---

## Print the example

A command can show the source it is about to write. Keep the printable version separate from the file content.

```python
import sys
from rosettes import highlight

source = "answer = 42"
preview = highlight(source, "python", formatter="terminal")
print(preview if sys.stdout.isatty() else source)
```

## Keep the saved file clean

Write `source` to disk. ANSI escape sequences belong in the terminal. If another command reads your output through a pipe, give it the unformatted version.

[Use the terminal formatter](/docs/formatters/terminal/)
