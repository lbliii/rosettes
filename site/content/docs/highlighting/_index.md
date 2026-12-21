---
title: "Highlight or tokenize source code with Rosettes"
description: "Choose a highlighting call, inspect tokens, emphasize selected lines or process multiple code blocks."
draft: false
weight: 20
lang: en
type: doc
cascade:
  type: doc
tags:
- highlighting
- api
keywords:
- highlight
- tokenize
- syntax
- code highlighting
- parallel highlighting
icon: code
nav_title: "Highlighting"
---

# Highlight or tokenize source code with Rosettes

Rosettes provides two core functions: `highlight()` for HTML output and `tokenize()` for raw tokens.

## Overview

| Function | Purpose | Returns |
|----------|---------|---------|
| `highlight()` | Generate HTML with syntax highlighting | `str` (HTML) |
| `tokenize()` | Get raw tokens for custom processing | `list[Token]` |
| `highlight_many()` | Parallel highlighting for multiple blocks | `list[str]` |
| `tokenize_many()` | Parallel tokenization | `list[list[Token]]` |

## Quick Example

```python
from rosettes import highlight, tokenize

# Get HTML output
html = highlight("def foo(): pass", "python")

# Get raw tokens
tokens = tokenize("def foo(): pass", "python")
for token in tokens:
    print(f"{token.type}: {token.value!r}")
```

## In This Section

:::{child-cards}
:columns: 1
:include: pages
:fields: title, description, icon
:::

