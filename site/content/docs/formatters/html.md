---
title: "Generate highlighted HTML fragments with Rosettes"
description: "Inspect the wrapper and token classes so your CSS selectors match the HTML a page receives."
draft: false
weight: 10
lang: en
type: doc
tags:
- html
- formatter
keywords:
- html formatter
- semantic
- pygments
icon: html
nav_title: "HTML Formatter"
---

# Generate highlighted HTML fragments with Rosettes

The default renderer escapes source text and wraps it in `<div><pre><code>`. [Add CSS](../../get-started/quickstart/) to see colors.

## Usage

The HTML formatter is used by default if no `formatter` is specified:

```python
from rosettes import highlight

code = 'def greet():\n    return "Hello"'
html = highlight(code, "python")
# or explicitly:
html = highlight(code, "python", formatter="html")
```

## Styling Modes

Use `css_class_style` to match your stylesheet. [Hybrid mode](../../styling/css-classes/#hybrid-mode) adds token-specific classes to semantic roles.

### Semantic Style (Default)

Uses readable, semantic class names (e.g., `.syntax-function`, `.syntax-declaration`).

```python
html = highlight(code, "python", css_class_style="semantic")
# Output: <span class="syntax-declaration">def</span>
```

### Pygments Style

Uses short, Pygments-compatible class names (e.g., `.nf`, `.k`). This allows you to use existing Pygments CSS themes.

```python
html = highlight(code, "python", css_class_style="pygments")
# Output: <span class="kd">def</span>
```

## Advanced Configuration

For a custom class on a selected line, call the formatter directly.
The high-level function builds its own line configuration.

```python
from rosettes import FormatConfig, HighlightConfig, HtmlFormatter, tokenize

source = 'def greet():\n    return "Hello"'
config = HighlightConfig(hl_lines=frozenset({2}), hl_line_class="changed")
formatter = HtmlFormatter(config=config)
wrapper = FormatConfig(css_class="rosettes", data_language="python")
html = formatter.format_string(iter(tokenize(source, "python")), wrapper)
assert '<span class="changed">' in html
```

## Optimizations

Without line options, `highlight()` uses pairs of token types and values.
With `hl_lines`, the formatter also needs source positions.

## Next Steps

- [[docs/styling/css-classes|CSS Classes]] — Reference for available classes
- [[docs/styling/pygments-themes|Pygments Themes]] — Using external CSS
