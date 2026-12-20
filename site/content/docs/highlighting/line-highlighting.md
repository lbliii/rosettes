---
title: "Highlight specific lines in HTML code blocks with Python"
nav_title: "Line Highlighting"
description: "Use Rosettes hl_lines to mark one line or a range, style the hll class with CSS and check how blank lines affect numbering."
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
and [compare the two highlighting calls](../../tutorials/migrate-from-pygments/). When debugging
[Python Markdown with CodeHilite](https://python-markdown.github.io/extensions/code_hilite/),
enable fenced code, declare the language and check that the generated
Pygments stylesheet uses the same wrapper class as the page.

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

The HTML formatter in Rosettes 0.2.0 accepts `show_linenos=True` but emits
neither numbers nor `.line` wrappers. For a gutter, put a separate column
beside the complete fragment so the lexer can still read multiline strings.

```python
def numbered(source, html):
    count = source.count("\n") + 1
    numbers = "\n".join(str(i) for i in range(1, count + 1))
    gutter = f'<pre class="lineno" aria-hidden="true">{numbers}</pre>'
    return f'<div class="listing">{gutter}{html}</div>'
```

### Styling Line Numbers

Match the font, padding and line height in both columns. Let the whole listing scroll.

```css
.listing { display: flex; overflow: auto; }
.listing pre { margin: 0; padding: 1em; font: 1rem/1.5 monospace; }
.listing .lineno { opacity: 0.7; text-align: right; user-select: none; }
```

## Combining Options

Pass the same source to both calls. Insert `listing` in the page body.

```python
html = highlight(source, "python", hl_lines={2})
listing = numbered(source, html)
```

## Performance Note

Line emphasis requires position tracking. For blocks without emphasized lines,
omit `hl_lines` and leave `show_linenos` off.

## Next Steps

[Style the tokens](../../styling/css-classes/) · [Highlight multiple blocks](../parallel/)
