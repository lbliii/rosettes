---
title: "Choosing between Rosettes and Pygments"
description: When Rosettes fits, how it compares to Pygments-style highlighters, and when to choose alternatives
draft: false
weight: 40
lang: en
type: doc
tags:
- choosing
- features
keywords:
- choosing
- features
- migration
- pygments alternative
- python syntax highlighter
icon: bar-chart
nav_title: "Choosing Rosettes"
---

# Choosing between Rosettes and Pygments

Check one real page before switching highlighters. Start with the code fences
you publish most often and one that needs a plugin.

## What Rosettes Offers

Rosettes is a pure Python package with no runtime dependencies. You can
render HTML at build time, print ANSI text or pass tokens to your own renderer.

## When Rosettes Fits

- You build a site on Python 3.14 or later and want the code to work without browser scripts.
- Your [language labels](../../reference/languages/) resolve and your theme can target the emitted classes.
- You have independent blocks to render and want to [measure batch performance](../performance/).

## Limitations

Keep your current renderer for unsupported languages, automatic language
detection, built-in line numbers or output such as LaTeX, RTF or SVG.
Rosettes accepts Pygments-style CSS names. Pygments plugins use a different API.

## Migration from Pygments

Switching to Rosettes is straightforward for HTML output:

```python
# Before (Pygments)
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter

code = "def greet(): pass"
lexer = get_lexer_by_name("python")
formatter = HtmlFormatter()
html = highlight(code, lexer, formatter)

# After (Rosettes)
from rosettes import highlight

html = highlight(code, "python", css_class_style="pygments")
```

Compare the spans around `def` and `greet` before reusing your theme. Rosettes emits `.kd` and `.n` here.

See [[docs/tutorials/migrate-from-pygments|Migration Guide]] for a complete walkthrough.
