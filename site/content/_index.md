---
title: Rosettes | Syntax highlighting in Python
description: Highlight source code in Python and put the result on a web page with a few lines of CSS.
layout: home
---

Install Rosettes in a Python 3.14+ environment. The package is in beta and has no runtime dependencies.

```bash
python -m pip install rosettes
```

```python
from rosettes import highlight

source = '''def greet():
    return "Hello"'''
html = highlight(source, "python")
print(html)
```

The result is an HTML fragment. Look for `<span class="syntax-declaration">def</span>`.
Your CSS sets the color of every declaration.

[Save a complete page with CSS](/docs/get-started/quickstart/)

## Continue

[Supported languages](/docs/reference/languages/) · [Styling](/docs/styling/) · [API reference](/docs/reference/api/) · [Architecture](https://github.com/lbliii/rosettes/blob/main/docs/architecture-guide.md)
