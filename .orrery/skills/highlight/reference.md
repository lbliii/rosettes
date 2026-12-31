# Rosettes API reference

Checked against `src/rosettes` in this repository (package version 0.2.1). There is no command-line interface. Public names are listed in `rosettes.__all__`.

## Install

PyPI name: `rosettes`. Requires Python `>=3.14`. Runtime dependencies: none.

```bash
python -m pip install rosettes
```

## High-level functions

### `highlight(code, language, formatter="html", *, hl_lines=None, show_linenos=False, css_class=None, css_class_style="semantic", start=0, end=None) -> str`

Returns formatted output. `formatter` is a name, alias, or `Formatter` instance.

| Argument | Notes |
| --- | --- |
| `language` | Canonical name or alias. Case-insensitive. |
| `formatter` | `"html"` / `"htm"`, `"terminal"` / `"ansi"` / `"console"`, `"null"` / `"none"`. |
| `hl_lines` | 1-based line numbers. `set[int]`, `frozenset[int]`, or `None`. |
| `show_linenos` | Prefixes each source line with `<span class="lineno">`. |
| `css_class` | HTML wrapper class. Default `"rosettes"` for semantic styles, `"highlight"` for pygments. |
| `css_class_style` | `"semantic"`, `"semantic-hybrid"`, or `"pygments"`. HTML only. |
| `start`, `end` | Slice of `code`. `end` is exclusive. |

Raises `LookupError` for an unknown language or formatter, `ValueError` for a bad range.

Default HTML shape:

```html
<div class="rosettes" data-language="python"><pre><code>...</code></pre></div>
```

`css_class_style="semantic-hybrid"` keeps the `.rosettes` wrapper and emits both a role class and a token class, for example `syntax-function syntax-name-builtin`.

### `tokenize(code, language, start=0, end=None) -> list[Token]`

`Token` is a `NamedTuple`: `type: TokenType`, `value: str`, `line: int = 1`, `column: int = 1`. `TokenType` is a `StrEnum`; `.name` is the enum name and `.value` is the Pygments-style class suffix (`KEYWORD_DECLARATION` → `"kd"`).

### `highlight_many(items, *, formatter="html", max_workers=None, css_class_style="semantic") -> list[str]`

`items` is an iterable of `(code, language)` tuples or `HighlightItem` objects. Empty input returns `[]`. Fewer than eight items run sequentially. `max_workers` defaults to `min(4, os.cpu_count() or 4)`.

### `HighlightItem(code, language, hl_lines=None, show_linenos=False)`

Frozen dataclass. Declared `hl_lines` type is `frozenset[int] | None`.

### `tokenize_many(items, *, max_workers=None) -> list[list[Token]]`

`items` is an iterable of `(code, language)` tuples. Same batch and worker defaults as `highlight_many()`.

### `content_hash(code, language, hl_lines=None, show_linenos=False) -> str`

SHA-256 hex digest for cache keys. `hl_lines` may be a `frozenset`, `set`, or `list`. No whitespace normalization.

## Registry

| Function | Signature | Result |
| --- | --- | --- |
| `get_lexer` | `(name: str) -> StateMachineLexer` | Cached lexer. `LookupError` if unknown. |
| `list_languages` | `() -> list[str]` | Sorted canonical names (60 in 0.2.1). |
| `supports_language` | `(name: str) -> bool` | True for names and aliases. |
| `get_formatter` | `(name: str) -> Formatter` | Cached formatter. `LookupError` if unknown. |
| `list_formatters` | `() -> list[str]` | `["html", "null", "terminal"]`. |
| `supports_formatter` | `(name: str) -> bool` | True for names and aliases. |

Lexer instances implement `tokenize(code, config=None, *, start=0, end=None)` and `tokenize_fast(code, start=0, end=None)`. Prefer module-level `tokenize()` unless you already hold a lexer.

## HTML, formatters, and themes

`HtmlFormatter(config=HighlightConfig(), css_class_style="semantic")` is the HTML renderer. `format_string(tokens, config=None) -> str` joins `format()`.

Palettes live in `rosettes.themes`:

```python
from rosettes.themes import get_palette, list_palettes, register_palette

list_palettes()
# ['bengal-blue', 'bengal-charcoal', 'bengal-snow-lynx', 'bengal-tiger',
#  'dracula', 'github', 'github-dark', 'github-light', 'monokai']

css = get_palette("bengal-tiger").generate_css()  # class_style="semantic" or "pygments"
css = get_palette("github").generate_css()        # adaptive light/dark; no to_css_vars()
vars_css = get_palette("monokai").to_css_vars(indent=2)
```

`register_palette(palette)` stores a `SyntaxPalette` or `AdaptivePalette` under `palette.name`. `get_palette` raises `LookupError` for an unknown name.

`SyntaxPalette.generate_css(*, class_style="semantic")` and `AdaptivePalette.generate_css(*, class_style="semantic")` emit a complete stylesheet. Only `"semantic"` selects `.syntax-*` rules; any other value emits Pygments selectors.

## Other public names

- `Lexer`, `Formatter`: protocols.
- `LexerConfig(strip_whitespace=False, tab_size=4)`
- `FormatConfig(css_class="highlight", wrap_code=True, class_prefix="", data_language=None)` — low-level default wrapper is `"highlight"`; `highlight()` overrides this.
- `HighlightConfig(hl_lines=frozenset(), show_linenos=False, css_class="highlight", lineno_class="lineno", hl_line_class="hll")`
- `profiled_highlight()` context manager and `get_accumulator()` for timings. `HighlightAccumulator.summary()` returns a dict.
- `__version__`: `"0.2.1"` in this checkout.

`rosettes.delegate.RosettesDelegate` is used by Patitas. `tokenize_range(source, start, end, language)` yields tokens for `source[start:end]`. `supports_language(language)` matches the registry.

## Errors and fallbacks

```python
from rosettes import highlight, supports_language

label = "js"
language = label if supports_language(label) else "plaintext"
html = highlight('const greeting = "Hello"', language)
```

Unknown names raise `LookupError`. `plaintext` (aliases include `text`, `plain`, `txt`) keeps the HTML wrapper and escapes the source.
