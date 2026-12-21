---
title: "Return plain text with the Rosettes null formatter"
description: "Keep the original text when a destination cannot display HTML or ANSI colors."
draft: false
weight: 30
lang: en
type: doc
tags:
- "null"
- raw
keywords:
- "null formatter"
- raw text
- benchmarking
icon: blur_off
nav_title: "Null Formatter"
---

# Return plain text with the Rosettes null formatter

The Null Formatter yields raw, unformatted text.

## Usage

Use the `"null"` or `"none"` alias:

```python
from rosettes import highlight

code = "def hello(): pass"
raw = highlight(code, "python", formatter="null")

print(raw == code)  # True
```

## Why use a Null Formatter?

Use a round trip to check that tokenization preserves the source.
For a plain download, keep the original string. The null formatter
doesn’t HTML-escape it.

## Performance

The timing includes lexing and joining the token values. Compare with HTML to estimate the extra work of adding markup.

---

## Next Steps

- [[docs/formatters/terminal|Terminal Formatter]] — ANSI colors for consoles
- [[docs/formatters/html|HTML Formatter]] — Optimized HTML output
