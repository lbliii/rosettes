# [![Rosettes — syntax highlighting for Python](https://raw.githubusercontent.com/lbliii/rosettes/main/site/brand/assets/readme.webp)](https://lbliii.github.io/rosettes/)

[![PyPI version](https://img.shields.io/pypi/v/rosettes.svg)](https://pypi.org/project/rosettes/)
[![Build Status](https://github.com/lbliii/rosettes/actions/workflows/tests.yml/badge.svg)](https://github.com/lbliii/rosettes/actions/workflows/tests.yml)
[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://pypi.org/project/rosettes/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

**Rosettes turns source code into HTML with a Python function.** Your stylesheet
gives the words their colors. Readers can see the result with JavaScript off.

[Try the colors](https://lbliii.github.io/rosettes/) · [Languages](https://lbliii.github.io/rosettes/docs/reference/languages/) · [API reference](https://lbliii.github.io/rosettes/docs/reference/api/)

[Highlight a line in a Python code sample](https://lbliii.github.io/rosettes/docs/highlighting/line-highlighting/)

## Highlight your first snippet

Make a page that shows this function.

```python
def greet():
    return "Hello"
```

Use Python 3.14 or later. Rosettes has no runtime dependencies.

```bash
python -m pip install rosettes
```

Save this as `example.py`, run `python example.py` and open `greeting.html` in a browser.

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

Look for a red `def` and a green string. To use the result in an existing page,
put `html` in the body and the rules in your stylesheet. The fragment already
includes `<pre><code>`. [See how the CSS works](https://lbliii.github.io/rosettes/docs/styling/).

## Switching from Pygments

Try `highlight(source, "python", css_class_style="pygments")` with your current stylesheet.

| Style | Wrapper | Declaration |
| --- | --- | --- |
| Default | `.rosettes` | `<span class="syntax-declaration">def</span>` |
| Pygments | `.highlight` | `<span class="kd">def</span>` |

Check one real page in both light and dark themes. Lexers can classify the
same word differently. Check any languages, plugins and output formats you
depend on before [migrating](https://lbliii.github.io/rosettes/docs/tutorials/migrate-from-pygments/).

[Compare the copied code with Pygments](https://lbliii.github.io/rosettes/docs/tutorials/migrate-from-pygments/#compare-the-copied-code).
If [Python-Markdown shows code without colors](https://lbliii.github.io/rosettes/docs/styling/css-classes/#why-python-markdown-code-blocks-have-no-colors), inspect the wrapper and token classes.
[Trace other problems in the published page](https://lbliii.github.io/lbliii/python-docs-troubleshooting/).

[Preview syntax highlighting and CSS](https://lbliii.github.io/lbliii/syntax-highlighting-playground/) · [Download the Python example](https://lbliii.github.io/lbliii/assets/labs/rosettes.zip) · [Pygments vs Rosettes on Python source](https://lbliii.github.io/lbliii/pygments-rosettes-highlighting/)

## More ways to use the same lexer

```python
from rosettes import highlight, highlight_many, tokenize

source = '''def greet():
    return "Hello"'''
print(highlight(source, "python", formatter="terminal"))

# Mark the second line for a tutorial. Style .hll in your CSS.
html = highlight(source, "python", hl_lines={2})

# Render code fences in document order.
blocks = [(source, "python"), ("const x = 42;", "javascript")]
fragments = highlight_many(blocks)

# Inspect the tokens for a custom renderer.
for token in tokenize(source, "python"):
    print(token.type.name, repr(token.value))
```

[Patitas](https://github.com/lbliii/patitas/blob/main/src/patitas/highlighting.py)
uses Rosettes for fenced code blocks with `patitas[syntax]`.
If you build a large site, [measure batch rendering](https://lbliii.github.io/rosettes/docs/about/performance/)
on your own pages. Free-threaded Python can process independent blocks in parallel.

## Development

From a source checkout, run `uv sync --group dev` and `uv run pytest`.

[Getting started](https://lbliii.github.io/rosettes/docs/get-started/) · [Formatters](https://lbliii.github.io/rosettes/docs/formatters/) · [Architecture](docs/architecture-guide.md) · [MIT license](LICENSE)

## Preview the documentation theme

Run `./studio.sh` with uv to build a temporary Pages site and open Plume
Studio. Pass a staged Pages directory to reuse an export. Click an element
to trace its styles, then use **Compare live** to try edits across the home
page and reader at phone or desktop widths. Review can patch local
presentation CSS. Generated theme files stay preview-only.
Stop with Ctrl-C.
