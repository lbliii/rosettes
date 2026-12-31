---
name: rosettes-highlight
description: Highlight source code with the Rosettes Python library. Use when an agent needs escaped HTML or terminal output, token streams, batch fence rendering, line highlighting, or Pygments-compatible CSS classes.
---

# Highlight code with Rosettes

Rosettes is a pure-Python syntax highlighter. Call `highlight()` for HTML or terminal text, or `tokenize()` when you need the token stream. There is no CLI. The PyPI package is `rosettes`. It needs Python 3.14+ and has no runtime dependencies.

Existing repo skills under `.cursor/skills/verify-rosettes/` are for verifying this checkout. This skill is for using the library.

## Install

```bash
python -m pip install rosettes
python -c "import rosettes; print(rosettes.__version__)"
```

In a uv project: `uv add rosettes`, then `uv run python`.

## Core API

Import from `rosettes`. Unknown languages and formatters raise `LookupError`. Out-of-range `start`/`end` raise `ValueError`. Check support with `supports_language(name)` instead of catching errors.

```python
highlight(
    code: str,
    language: str,
    formatter: str | Formatter = "html",
    *,
    hl_lines: set[int] | frozenset[int] | None = None,
    show_linenos: bool = False,
    css_class: str | None = None,
    css_class_style: Literal["semantic", "pygments", "semantic-hybrid"] = "semantic",
    start: int = 0,
    end: int | None = None,
) -> str

tokenize(code: str, language: str, start: int = 0, end: int | None = None) -> list[Token]

highlight_many(
    items: Iterable[tuple[str, str] | HighlightItem],
    *,
    formatter: str | Formatter = "html",
    max_workers: int | None = None,
    css_class_style: Literal["semantic", "pygments", "semantic-hybrid"] = "semantic",
) -> list[str]

tokenize_many(items: Iterable[tuple[str, str]], *, max_workers: int | None = None) -> list[list[Token]]
```

- Default HTML wraps the block in `<div class="rosettes" data-language="..."><pre><code>...`. Tokens use readable classes such as `syntax-declaration`.
- `css_class_style="pygments"` uses `<div class="highlight">` and Pygments classes such as `kd`.
- `hl_lines` is 1-based and wraps those lines in `<span class="hll">`. Style `.hll` in CSS.
- Formatters: `html` (alias `htm`), `terminal` (aliases `ansi`, `console`), `null` (alias `none`).
- `list_languages()` returns 60 canonical names. Aliases such as `py`, `js`, and `py3` work in `highlight()` and `tokenize()`.
- Batches of fewer than eight items in `highlight_many()` / `tokenize_many()` run sequentially. Results stay in input order.
- `HighlightItem(code, language, hl_lines=None, show_linenos=False)` is how a batch item requests line marks. Pass `hl_lines` as a `frozenset`.

Full signatures, registry helpers, palettes, and token fields: [reference.md](reference.md).

## Examples

### HTML page

```python
from pathlib import Path
from rosettes import highlight

source = '''def greet():
    return "Hello"'''
html = highlight(source, "python")
css = """
.rosettes pre { background: #f7f3e9; color: #191518; padding: 1em; overflow: auto; }
.rosettes .syntax-declaration, .rosettes .syntax-control { color: #b32615; }
.rosettes .syntax-variable { color: #782678; }
.rosettes .syntax-string { color: #11634c; }
"""
Path("greeting.html").write_text(
    f"<!doctype html><meta charset=utf-8><style>{css}</style>{html}",
    encoding="utf-8",
)
```

The HTML fragment has no colors until a stylesheet matches the wrapper and token classes.

### Terminal, marked lines, and tokens

```python
from rosettes import highlight, tokenize

source = '''def greet():
    return "Hello"'''
print(highlight(source, "python", formatter="terminal"))
marked = highlight(source, "python", hl_lines={2})
for token in tokenize(source, "python"):
    print(token.type.name, repr(token.value))
```

### Fences in document order

```python
from rosettes import HighlightItem, highlight_many, supports_language

blocks = [
    HighlightItem('def greet():\n    return "Hello"', "python", hl_lines=frozenset({2})),
    ("const x = 42;", "javascript"),
]
# Unknown fence labels: fall back to plaintext so the wrapper still escapes the text.
safe = "js" if supports_language("js") else "plaintext"
fragments = highlight_many(blocks)
```

## Pitfalls

- HTML is escaped (`"` becomes `&quot;`, `<` becomes `&lt;`). Do not unescape it before inserting into a page.
- Default CSS must target `.rosettes .syntax-*`. A Pygments stylesheet aimed at `.highlight .kd` needs `css_class_style="pygments"`.
- `generate_css()` accepts `"semantic"` or `"pygments"`. `"semantic-hybrid"` falls through to Pygments selectors, which will not match hybrid HTML.
- The adaptive `"github"` palette has `generate_css()` and no `to_css_vars()`. Use `get_palette("github-light")` or `"github-dark"` for CSS variables.
- `get_lexer()` and `get_formatter()` are already cached. Do not keep a second cache.
- Lexer `tokenize()` takes `start` and `end` as keyword-only arguments. Prefer the module-level `tokenize()` / `highlight()` `start` and `end` parameters.
- `highlight_many()` cannot set per-item `css_class`, `start`, or `end`. Call `highlight()` for those.
- Concatenating token values reconstructs the sliced source. Do not drop whitespace tokens if you need a round trip.
- This checkout's `verify-rosettes` skill is for maintainers. Users of the published package only need `pip install rosettes`.

## Docs

- Home: https://lbliii.github.io/rosettes/
- Install: https://lbliii.github.io/rosettes/docs/get-started/installation/
- API: https://lbliii.github.io/rosettes/docs/reference/api/
- Languages: https://lbliii.github.io/rosettes/docs/reference/languages/
- CSS classes: https://lbliii.github.io/rosettes/docs/styling/css-classes/
- Line highlighting: https://lbliii.github.io/rosettes/docs/highlighting/line-highlighting/
- Pygments migration: https://lbliii.github.io/rosettes/docs/tutorials/migrate-from-pygments/
