---
title: "Create a syntax-highlighted HTML page with Python"
description: "Render a Python function with Rosettes, add CSS and open the finished HTML file in a browser."
draft: false
weight: 20
lang: en
type: doc
tags:
- quickstart
- tutorial
keywords:
- quickstart
- first steps
- hello world
icon: zap
nav_title: "Quickstart"
---

# Create a syntax-highlighted HTML page with Python

Rosettes produces a fragment of HTML. To see colors in a browser, put that fragment and a matching stylesheet in the same document. Start with this function.

```python
def greet():
    return "Hello"
```

## 1. Install

Use Python 3.14 or later. If you use uv, see [installation](../installation/).

```bash
python -m pip install rosettes
```

## 2. Highlight Code

Save this as `example.py` in an empty folder.

```python
from pathlib import Path
from rosettes import highlight

source = '''def greet():
    return "Hello"'''
html = highlight(source, "python")
css = """
.rosettes pre {
  background: #f7f3e9;
  color: #191518;
  padding: 1em;
  overflow: auto;
}
.rosettes .syntax-declaration,
.rosettes .syntax-control { color: #b32615; }
.rosettes .syntax-variable { color: #782678; }
.rosettes .syntax-string { color: #11634c; }
"""
page = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Greeting</title>
<style>{css}</style>
<body>{html}</body>
</html>"""
output = Path("greeting.html")
output.write_text(page, encoding="utf-8")
```

Run `python example.py` and open `greeting.html`. You’ll see a red `def`, a purple
`greet` and a green `"Hello"`. Change `#11634c` and run the script again to recolor the string.

**Adding the snippet to an existing page?** Put the CSS in your stylesheet and
insert the HTML fragment in the body. Rosettes includes the surrounding
`<div class="rosettes">`, `<pre>` and `<code>`. If you see literal tags,
check whether your template escaped the fragment. Keep escaping enabled for other data.

**No color?** Inspect `def`. Its span has the class `syntax-declaration`.
If your stylesheet targets `.highlight .kd`, [use Pygments classes](../../styling/pygments-themes/).

## 3. Try Different Languages

Replace the assignments to `source` and `html` with these two lines. Run the script again and refresh the page.

```python
source = 'const greeting = "Hello"'
html = highlight(source, "javascript")
```

## 4. Check Available Languages

Rosettes takes a language name or alias. Use `plaintext` for a fence with an unknown label.

```python
from rosettes import list_languages, supports_language

print(supports_language("js"))  # True
print(list_languages())
```

## 5. Add Line Numbers

Pass `show_linenos=True` to emit a `<span class="lineno">` on each source line.
See [line numbers](../../highlighting/line-highlighting/#line-numbers) for the markup and CSS.

```python
html = highlight(source, "python", show_linenos=True)
```

## 6. Highlight Specific Lines

With the original greeting, change the call and add one CSS rule to draw attention to `return`.
Lines start at one.

```python
html = highlight(source, "python", hl_lines={2})
```

```css
.rosettes .hll { background: #ffe6a3; }
```

## Next Steps

[Find a language](../../reference/languages/) · [Build a theme](../../styling/custom-themes/) · [Render several blocks](../../highlighting/parallel/)
