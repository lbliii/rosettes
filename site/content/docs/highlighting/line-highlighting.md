---
title: "Highlight specific lines in HTML code blocks with Python"
nav_title: "Line Highlighting"
description: "Highlight specific lines with Python, align line numbers when code wraps and reuse a Pygments theme with Rosettes."
draft: false
weight: 30
lang: en
type: doc
tags:
- highlighting
- lines
keywords:
- hl_lines
- line numbers
- show_linenos
icon: list
---

# Line Highlighting

## Highlight Specific Lines

Use `hl_lines` to point to an edit. Count from one, including blank lines.
This example puts a span with class `hll` around the second line, including its indentation.

```python
from rosettes import highlight

source = 'def greet():\n    return "Hello"'
html = highlight(source, "python", hl_lines={2})
print(html)
```

With a background on `.hll`, the return statement stands out.

<pre><code>def greet():
    <mark>return "Hello"</mark></code></pre>

### Why is the line still plain?

Open the generated HTML and find `class="hll"`. If it is missing, check
the line count. Adding a blank line before `return` moves the statement
to line three, so the call needs `hl_lines={3}`.

If the span is present, try the CSS below. A stylesheet scoped to
`.highlight` or `.codehilite` will miss the default `.rosettes` wrapper.
To keep your existing CSS, [enable Pygments class names](../../styling/pygments-themes/)
and [compare the two highlighting calls](../../tutorials/migrate-from-pygments/). If every token looks the same, [trace a plain Python Markdown fence from HTML to CSS](../../styling/css-classes/#why-python-markdown-code-blocks-have-no-colors).

### Multiple Lines

Use `hl_lines={2, 4}` for two separate lines or `hl_lines=set(range(2, 5))` for lines 2 through 4.

### Styling Highlighted Lines

Add a background to the selected text. Keep the span inline because the source already contains line breaks.

```css
.rosettes .hll { background: #ffe6a3; color: #191518; }
```

To see the result, add the following to the first Python example and open
`greeting.html`. The return line gets a pale yellow background.

```python
from pathlib import Path

style = ".rosettes .hll { background: #ffe6a3; color: #191518; }"
Path("greeting.html").write_text(
    f"<!doctype html><title>Greeting</title><style>{style}</style>{html}",
    encoding="utf-8",
)
```

Check the token colors against the new background. Name the change in the surrounding text too, for example “Replace the greeting on line 2.”

## Line Numbers

Pass `show_linenos=True` to put a `<span class="lineno">` at the start of
each source line. Style `.lineno` in CSS. The number stays on the same
row as the code, so wrapped lines keep their source numbers.

```python
from rosettes import highlight

source = 'def greet():\n    return "Hello"'
html = highlight(source, "python", show_linenos=True)
print(html)
```

The formatter writes markup such as `<span class="lineno">1</span>` before
the first line. `HighlightConfig.lineno_class` defaults to `"lineno"`.

### Styling Line Numbers

Keep the number inline with the code. Match font and line height.

```css
.rosettes .lineno {
  opacity: 0.7;
  text-align: right;
  user-select: none;
  display: inline-block;
  min-width: 2.5em;
  padding-right: 1.5em;
}
```

### Why do line numbers drift after I apply a Pygments theme?

The code looks right on a wide screen. On a phone a long line wraps.
Because each `.lineno` sits on the same source line as the code, the
number stays with that line. A separate gutter column can drift,
because it counts source lines while the browser lays out visual rows.

If your custom stylesheet targets `.highlight .k`, ask Rosettes for
Pygments-style classes. Inspect the actual tokens before reusing a
[Pygments stylesheet](https://pygments.org/docs/quickstart/#bringing-in-the-styles).

```python
from pathlib import Path
from rosettes import highlight

source = 'def greeting(name):\n    return name'
html = highlight(source, "python", css_class_style="pygments", show_linenos=True)
assert 'class="highlight"' in html and 'class="lineno"' in html
css = """
.highlight { overflow:auto; max-width:18ch; }
.highlight pre, .highlight code { font: 1rem/1.5 monospace; }
.highlight .lineno { user-select:none; }
.highlight .k, .highlight .kd { color:#7138a7; font-weight:bold; }
"""
Path("theme.html").write_text(
    "<!doctype html><title>Gutter check</title><style>" + css + "</style>"
    + html, encoding="utf-8"
)
```

Open `theme.html`. The purple `return` stays beside 2. If it stays
aligned but loses color, look for `.rosettes .syntax-control` versus
`.highlight .k`. The default [Patitas Markdown integration](https://lbliii.github.io/patitas/docs/syntax/code/)
uses semantic classes. Match that wrapper and selector when styling a
rendered guide.

## Combining Options

Pass both options on the same call.

```python
html = highlight(source, "python", hl_lines={2}, show_linenos=True)
```

## Performance Note

Line emphasis requires position tracking. For blocks without emphasized lines,
omit `hl_lines` and leave `show_linenos` off.

## Next Steps

[Style the tokens](../../styling/css-classes/) · [Highlight multiple blocks](../parallel/)
