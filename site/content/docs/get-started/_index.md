---
title: "Start highlighting code with Rosettes"
description: "Install the package, highlight a small Python function and inspect the HTML it returns."
draft: false
weight: 10
lang: en
type: doc
tags:
- onboarding
- quickstart
keywords:
- getting started
- installation
- quickstart
- python syntax highlighter
- code highlighting
- pygments alternative
category: onboarding
cascade:
  type: doc
icon: arrow-clockwise
nav_title: "Get Started"
---

[Make a page with CSS](./quickstart/) or inspect the HTML first.

## Install

In a Python 3.14+ environment, run this command.

```bash
python -m pip install rosettes
```

[Other installation options](./installation/)

## Highlight Code

```python
from rosettes import highlight

source = '''def greet():
    return "Hello"'''
html = highlight(source, "python")
print(html)
```

Look for `<span class="syntax-declaration">def</span>` in the output.
Rosettes marks each part of the function. CSS supplies the colors.

## What's Next?

- [Save the greeting as a web page](./quickstart/) with a small stylesheet.
- [Print it in a terminal](../formatters/terminal/) with ANSI colors.
- [Match an existing Pygments theme](../styling/pygments-themes/).

## Quick Links

[Languages and aliases](../reference/languages/) · [API reference](../reference/api/) · [Choosing Rosettes](../about/comparison/)
