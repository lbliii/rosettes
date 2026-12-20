---
title: API Reference
nav_title: API
description: Auto-generated API documentation from source code
draft: false
weight: 40
lang: en
type: doc
cascade:
  type: doc
  nav_root: true
menu:
  main:
    weight: 40
icon: code
---

# API Reference

This index follows the source on the main branch. It can include changes since
the last release. For examples tested with Rosettes 0.2.0, see the
[guide to the public API](/docs/reference/api/).

## Modules

:::{child-cards}
:columns: 1
:include: sections
:fields: title, description
:::

## Quick Links

| Module | Description |
|--------|-------------|
| [`rosettes`](./rosettes/) | Main package — `highlight()`, `tokenize()`, `highlight_many()` |
| [`rosettes.formatters`](./rosettes/formatters/) | HTML, terminal and plain text |
| [`rosettes.lexers`](./rosettes/lexers/) | Language lexer state machines |
| [`rosettes.themes`](./rosettes/themes/) | Theme and palette definitions |

## See Also

- [[docs/reference/api|Hand-written API Reference]] — Curated API documentation with examples
- [[docs/reference/token-types|Token Types]] — Complete TokenType enum reference
- [[docs/reference/languages|Supported Languages]] — Language names and aliases
