---
title: "Configure Rosettes lexers and formatters"
description: "Compare formatter defaults for wrapper elements, class prefixes and language attributes with per-call options."
draft: false
weight: 40
lang: en
type: doc
tags:
- configuration
- reference
keywords:
- configuration
- options
- settings
icon: settings
nav_title: "Configuration"
---

# Configure Rosettes lexers and formatters

For most pages, pass options to [highlight()](../api/). Use the frozen
configuration objects when calling a lexer or formatter directly.

## FormatConfig

### Fields

| Field | Default | Effect |
| --- | --- | --- |
| `css_class` | `"highlight"` | Wrapper class |
| `wrap_code` | `True` | Include the wrapper, pre and code elements |
| `class_prefix` | `""` | Prefix token classes |
| `data_language` | `None` | Optional language attribute on the wrapper |

### Example

```python
from rosettes import FormatConfig, HtmlFormatter, get_lexer

tokens = get_lexer("python").tokenize("x = 1")
wrapper = FormatConfig(css_class="my-code", data_language="python")
html = HtmlFormatter().format_string(tokens, wrapper)
print(html)
```

## HighlightConfig

### Fields

| Field | Default | Effect |
| --- | --- | --- |
| `hl_lines` | `frozenset()` | Lines to mark, starting at one |
| `hl_line_class` | `"hll"` | Class on the marked span |
| `css_class` | `"highlight"` | Container setting. Pass the wrapper through `FormatConfig` when formatting directly. |
| `show_linenos` | `False` | Prefix each source line with a line-number span |
| `lineno_class` | `"lineno"` | Class on each line-number span |

### Example

```python
from rosettes import HighlightConfig, HtmlFormatter, get_lexer

config = HighlightConfig(hl_lines=frozenset({2}), hl_line_class="changed")
formatter = HtmlFormatter(config=config)
tokens = get_lexer("python").tokenize("x = 1\nprint(x)")
print(formatter.format_string(tokens))
```

## LexerConfig

`LexerConfig(strip_whitespace=False, tab_size=4)` holds whitespace and tab settings.
Check the lexer you use for support. The high-level functions don’t take a lexer configuration.

## High-Level API Defaults

`highlight(code, "python")` uses the HTML formatter, semantic classes, no line
options and the wrapper `.rosettes`. Hybrid mode keeps this wrapper.
Pygments mode selects `.highlight`. Override either with `css_class`.

## Immutability

Use `replace()` to keep one configuration and change a field for a second page.

```python
from dataclasses import replace
from rosettes import FormatConfig

default = FormatConfig(css_class="code")
tutorial = replace(default, css_class="example")
```

## Environment Variables

Your build script can read an environment variable and pass the style explicitly.

```python
import os
from rosettes import highlight

style = os.getenv("ROSETTES_CSS_STYLE", "semantic")
if style not in {"semantic", "semantic-hybrid", "pygments"}:
    raise ValueError("Unknown CSS style")
html = highlight("print(42)", "python", css_class_style=style)
```
