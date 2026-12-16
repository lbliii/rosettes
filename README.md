# [![Rosettes — syntax highlighting for Python](https://raw.githubusercontent.com/lbliii/rosettes/main/site/brand/assets/readme.webp)](https://lbliii.github.io/rosettes/)

[![PyPI version](https://img.shields.io/pypi/v/rosettes.svg)](https://pypi.org/project/rosettes/)
[![Build Status](https://github.com/lbliii/rosettes/actions/workflows/tests.yml/badge.svg)](https://github.com/lbliii/rosettes/actions/workflows/tests.yml)
[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://pypi.org/project/rosettes/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

**Highlight code in Python and keep the stylesheet you already use.**

Rosettes turns source code into HTML, terminal output or tokens for a custom renderer.
Generate HTML when you build your docs and readers get highlighted examples
even with JavaScript turned off. The package has no runtime dependencies.

[Patitas](https://github.com/lbliii/patitas/blob/main/src/patitas/highlighting.py)
uses Rosettes for fenced code blocks when you install `patitas[syntax]`.
That’s how a Python example in a [Furatena](https://github.com/lbliii/furatena) guide gets its
syntax colors.

[Try the palettes](https://lbliii.github.io/rosettes/) · [Styling guide](https://lbliii.github.io/rosettes/docs/styling/) · [API reference](https://lbliii.github.io/rosettes/docs/reference/)

## Highlight your first snippet

Install on Python 3.14 or later.

```sh
python -m pip install rosettes
```

```python
from rosettes import highlight

code = "def greet(): pass"
print(highlight(code, "python"))
print(highlight(code, "python", css_class_style="pygments"))
```

Look for the word `def` in the two outputs.

| Style | Wrapper | Declaration |
| --- | --- | --- |
| Default | `.rosettes` | `<span class="syntax-declaration">def</span>` |
| Pygments | `.highlight` | `<span class="kd">def</span>` |

Starting fresh? Add this rule to your page to give declarations their own color.

```css
.rosettes .syntax-declaration {
  color: #873249;
  font-weight: bold;
}
```

## Switching from Pygments

Choose Rosettes when you want descriptive CSS selectors, a dependency-free
Python install or a batch API for a site build. If you depend on a particular
Pygments plugin, check that Rosettes covers the same language and output first.

Try one real page with `css_class_style="pygments"` and your existing CSS.
The option maps class names. Two lexers can classify the same word differently,
so compare your declarations, strings and comments in light and dark themes.
[Check your theme](https://lbliii.github.io/rosettes/docs/styling/pygments-themes/).

## More ways to use the same lexer

```python
from rosettes import highlight, highlight_many, supports_language, tokenize

# Explain a change in a tutorial.
snippet = "x = 42\nprint(x)"
html = highlight(snippet, "python", show_linenos=True, hl_lines={2})
print(highlight(snippet, "python", formatter="terminal"))

# Render the code fences in a document in input order.
blocks = [(snippet, "python"), ("const x = 42;", "javascript")]
fragments = highlight_many(blocks)

# Check a language tag and inspect the tokens for a custom renderer.
if supports_language("python"):
    for token in tokenize("x = 42", "python"):
        print(token.type.name, repr(token.value))
```

Rosettes uses hand-written state machines to identify tokens. Formatting
happens separately, so a terminal tool and a documentation site can share
the same lexer. On free-threaded Python, independent blocks can run in
parallel. Measure your own workload with the [parallel benchmark](benchmarks/benchmark_parallel.py).

## Development

From a source checkout, run `uv sync --group dev` and `uv run pytest`.

[Getting started](https://lbliii.github.io/rosettes/docs/get-started/) · [Formatters](https://lbliii.github.io/rosettes/docs/formatters/) · [Architecture](docs/architecture-guide.md) · [MIT license](LICENSE)
