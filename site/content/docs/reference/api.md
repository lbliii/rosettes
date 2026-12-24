---
title: "Rosettes Python function signatures and examples"
description: "Check the arguments and return values for highlighting code, tokenizing source and selecting a formatter."
draft: false
weight: 10
lang: en
type: doc
tags:
- api
- reference
keywords:
- api
- functions
- highlight
- tokenize
icon: code
nav_title: "API Reference"
---

# Rosettes Python function signatures and examples

For the published 0.2.0 API, start with `highlight()` for a string or `tokenize()` for tokens. The [module index](/api/) tracks the source checkout.

## High-Level Functions

### `highlight()`

Highlight source code and return formatted output.

```python
def highlight(
    code: str,
    language: str,
    formatter: str | Formatter = "html",
    *,
    hl_lines: set[int] | frozenset[int] | None = None,
    show_linenos: bool = False,
    css_class: str | None = None,
    css_class_style: str = "semantic",
    start: int = 0,
    end: int | None = None,
) -> str: ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | `str` | required | Source code to highlight |
| `language` | `str` | required | Language name or alias |
| `formatter` | `str \| Formatter` | `"html"` | Formatter name or instance |
| `hl_lines` | `set[int] \| None` | `None` | 1-based line numbers to highlight |
| `show_linenos` | `bool` | `False` | Prefix each source line with `<span class="lineno">` |
| `css_class` | `str \| None` | `None` | Container CSS class (HTML only) |
| `css_class_style` | `str` | `"semantic"` | `"semantic"`, `"semantic-hybrid"` or `"pygments"` (HTML only) |
| `start` | `int` | `0` | Starting index in source string |
| `end` | `int \| None` | `None` | Exclusive end index in source string |

**Returns:** Formatted string with syntax-highlighted code.

**Raises** `LookupError` for an unknown language or formatter and `ValueError` for an invalid range.

**Example:**

```python
from rosettes import highlight

code = 'def greet():\n    return "Hello"'
html = highlight(code, "python")
ansi = highlight(code, "python", formatter="terminal")
marked = highlight(code, "python", hl_lines={2})
```

---

### `tokenize()`

Tokenize source code without formatting.

```python
def tokenize(
    code: str,
    language: str,
    start: int = 0,
    end: int | None = None,
) -> list[Token]: ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | `str` | required | Source code to tokenize |
| `language` | `str` | required | Language name or alias |
| `start` | `int` | `0` | Starting index in source string |
| `end` | `int \| None` | `None` | Exclusive end index in source string |

**Returns:** List of `Token` objects.

**Raises** `LookupError` for an unknown language and `ValueError` for an invalid range.

**Example:**

```python
from rosettes import tokenize

tokens = tokenize("x = 42", "python")
for token in tokens:
    print(f"{token.type.name}: {token.value!r}")
```

---

## Parallel Functions

### `highlight_many()`

Return one result per input block. Batches of fewer than eight run sequentially.

```python
def highlight_many(
    items: Iterable[tuple[str, str] | HighlightItem],
    *,
    formatter: str | Formatter = "html",
    max_workers: int | None = None,
    css_class_style: str = "semantic",
) -> list[str]: ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `items` | `Iterable` | required | (code, language) pairs or `HighlightItem` objects |
| `formatter` | `str \| Formatter` | `"html"` | Formatter name or instance |
| `max_workers` | `int \| None` | `min(4, cpu_count)` | Thread count |
| `css_class_style` | `str` | `"semantic"` | Class style for all blocks (HTML only) |

**Returns:** List of formatted strings in same order as input.

**Example:**

```python
from rosettes import highlight_many

blocks = [
    ("def foo(): pass", "python"),
    ("const x = 1;", "javascript"),
]
results = highlight_many(blocks)
```

---

### `tokenize_many()`

Tokenize multiple code blocks in parallel.

```python
def tokenize_many(
    items: Iterable[tuple[str, str]],
    *,
    max_workers: int | None = None,
) -> list[list[Token]]: ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `items` | `Iterable[tuple[str, str]]` | required | (code, language) tuples |
| `max_workers` | `int \| None` | `min(4, cpu_count)` | Thread count |

**Returns:** List of token lists in same order as input.

---

## Registry Functions

### `get_lexer()`

Get a lexer instance by name or alias.

```python
def get_lexer(name: str) -> Lexer: ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Language name or alias |

**Returns:** Lexer instance.

**Raises:** `LookupError` if language is not supported.

**Example:**

```python
from rosettes import get_lexer

lexer = get_lexer("python")
tokens = list(lexer.tokenize("x = 1"))
```

---

### `list_languages()`

List all supported language names.

```python
def list_languages() -> list[str]: ...
```

**Returns:** Sorted list of canonical language names.

**Example:**

```python
from rosettes import list_languages

languages = list_languages()
print(len(languages))  # 60 in 0.2.0
print(languages[:5])   # ['bash', 'c', 'clojure', 'cpp', 'csharp']
```

---

### `supports_language()`

Check if a language is supported.

```python
def supports_language(name: str) -> bool: ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Language name or alias to check |

**Returns:** `True` if supported, `False` otherwise.

**Example:**

```python
from rosettes import supports_language

supports_language("python")  # True
supports_language("py")      # True (alias)
supports_language("cobol")   # False
```

---

### `get_formatter()`

Get a formatter instance by name or alias.

```python
def get_formatter(name: str) -> Formatter: ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Formatter name or alias |

**Returns:** Formatter instance.

**Raises:** `LookupError` if formatter is not supported.

---

### `list_formatters()`

List all supported formatter names.

```python
def list_formatters() -> list[str]: ...
```

**Returns:** Sorted list of canonical formatter names.

---

### `supports_formatter()`

Check if a formatter is supported.

```python
def supports_formatter(name: str) -> bool: ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Formatter name or alias to check |

**Returns:** `True` if supported, `False` otherwise.

---

## Types

### `Token`

Immutable token representing a piece of highlighted code.

```python
class Token(NamedTuple):
    type: TokenType
    value: str
    line: int = 1
    column: int = 1
```

**Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `type` | `TokenType` | Semantic token type |
| `value` | `str` | The actual text content |
| `line` | `int` | 1-based line number |
| `column` | `int` | 1-based column number |

---

### `TokenType`

Enumeration of all token types. See [[docs/reference/token-types|Token Types]] for complete list.

```python
class TokenType(StrEnum):
    KEYWORD = "k"
    NAME = "n"
    STRING = "s"
    # ... 60+ types
```

---

## Protocols

### `Lexer`

Protocol for lexer implementations.

```python
class Lexer(Protocol):
    name: str
    aliases: tuple[str, ...]
    filenames: tuple[str, ...]
    mimetypes: tuple[str, ...]
    
    def tokenize(
        self,
        code: str,
        config: LexerConfig | None = None,
        start: int = 0,
        end: int | None = None,
    ) -> Iterator[Token]: ...
    
    def tokenize_fast(
        self,
        code: str,
        start: int = 0,
        end: int | None = None,
    ) -> Iterator[tuple[TokenType, str]]: ...
```

---

### `Formatter`

Protocol for formatter implementations.

```python
class Formatter(Protocol):
    name: str

    def format(
        self,
        tokens: Iterator[Token],
        config: FormatConfig | None = None,
    ) -> Iterator[str]: ...

    def format_fast(
        self,
        tokens: Iterator[tuple[TokenType, str]],
        config: FormatConfig | None = None,
    ) -> Iterator[str]: ...
```

---

The protocol also requires `format_string()` and `format_string_fast()` with the same inputs and a `str` result. See [custom formatters](../../extending/custom-formatter/).

## Configuration Classes

### `FormatConfig`

These are the low-level defaults. [Configuration](../configuration/) explains how `highlight()` chooses a wrapper.

```python
@dataclass(frozen=True)
class FormatConfig:
    css_class: str = "highlight"
    wrap_code: bool = True
    class_prefix: str = ""
    data_language: str | None = None
```

### `HighlightConfig`

Configuration for line highlighting.

```python
@dataclass(frozen=True)
class HighlightConfig:
    hl_lines: frozenset[int] = frozenset()
    show_linenos: bool = False
    css_class: str = "highlight"
    lineno_class: str = "lineno"
    hl_line_class: str = "hll"
```

---

## Module Attributes

### `__version__`

Current version string.

```python
from rosettes import __version__
print(__version__)
```
