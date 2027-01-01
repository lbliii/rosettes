"""Rosettes — Modern syntax highlighting for Python 3.14t.

A pure-Python syntax highlighter designed for free-threaded Python.
All lexers are hand-written state machines with O(n) guaranteed performance
and zero ReDoS vulnerability.

**Public API:**

- `highlight()`: Highlight code and return formatted HTML/terminal output
- `tokenize()`: Get raw tokens for analysis or custom formatting
- `highlight_many()`: Parallel highlighting for multiple code blocks
- `tokenize_many()`: Parallel tokenization for multiple code blocks

**Example:**

```python
>>> from rosettes import highlight
>>> html = highlight("def foo(): pass", "python")
>>> print(html)
<div class="highlight">...</div>
```

**Design Philosophy:**

Why hand-written state machines instead of regex?

1. **Security**: Regex-based lexers are vulnerable to ReDoS attacks where
   crafted input causes exponential backtracking. State machines have O(n)
   guaranteed performance — no input can cause slowdown.

2. **Thread-Safety**: Each tokenize() call uses only local variables.
   No shared mutable state means true parallelism on Python 3.14t without
   locks or synchronization.

3. **Predictability**: Single-pass, character-by-character processing.
   No hidden backtracking, no surprising performance cliffs.

4. **Debuggability**: Explicit state transitions are easier to trace
   than regex match failures.

**Architecture:**

Lexer Pipeline:

    code → Lexer.tokenize() → Token stream → Formatter.format() → HTML/ANSI

Key Components:

- `rosettes._registry`: Lazy lexer loading with O(1) alias lookup
- `rosettes._protocol`: Lexer/Formatter contracts (Protocol-based)
- `rosettes.lexers._state_machine`: Base class for all lexers
- `rosettes.formatters.html`: Primary HTML output with semantic classes
- `rosettes.themes`: Color palettes and CSS generation

Memory Model:

- **Lexers**: Stateless singletons (cached via functools.cache)
- **Formatters**: Immutable frozen dataclasses
- **Tokens**: NamedTuples (minimal memory, hashable)

**Thread-Safety:**

All public APIs are thread-safe by design:

- Lexers use only local variables during tokenization
- Formatter state is immutable (frozen dataclasses)
- Registry uses functools.cache for thread-safe memoization

```python
# ❌ WRONG: Caching lexer instances (already cached internally)
my_lexer_cache = {}
my_lexer_cache["python"] = get_lexer("python")

# ✅ CORRECT: Just call get_lexer() — it's cached via functools.cache
lexer = get_lexer("python")
```

**Parallel Processing (3.14t):**

Rosettes supports parallel tokenization for maximum performance on
free-threaded Python. Use `highlight_many()` for multiple code blocks.

Performance Notes:

- **Sequential**: ~50µs per small code block
- **Parallel (4 workers)**: ~15µs per block for batches of 100+
- Thread overhead makes parallel slower for < 8 items

**Free-Threading Declaration:**

This module declares itself safe for free-threaded Python via
the `_Py_mod_gil` attribute (PEP 703).

**See Also:**

- `rosettes._protocol`: Lexer and Formatter protocol definitions
- `rosettes._registry`: Language registry with alias support
- `rosettes.formatters.html`: HTML formatter with semantic CSS classes
- `rosettes.themes`: Theme palettes and CSS generation
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from time import perf_counter as _perf_counter
from typing import TYPE_CHECKING, Literal

from rosettes._config import FormatConfig, HighlightConfig, LexerConfig
from rosettes._formatter_registry import get_formatter, list_formatters, supports_formatter
from rosettes._protocol import Formatter, Lexer
from rosettes._registry import (
    get_lexer,
    list_languages,
    supports_language,
)
from rosettes._types import Token, TokenType
from rosettes.formatters import HtmlFormatter
from rosettes.profiling import HighlightAccumulator, get_accumulator, profiled_highlight

if TYPE_CHECKING:
    from collections.abc import Iterable

__version__ = "0.2.1"

__all__ = [
    "FormatConfig",
    "Formatter",
    # Profiling
    "HighlightAccumulator",
    "HighlightConfig",
    # Parallel API (3.14t optimized)
    "HighlightItem",
    # Formatters
    "HtmlFormatter",
    # Protocols
    "Lexer",
    # Configuration
    "LexerConfig",
    # Types
    "Token",
    "TokenType",
    # Version
    "__version__",
    # Cache keys
    "content_hash",
    "get_accumulator",
    "get_formatter",
    # Registry
    "get_lexer",
    # High-level API
    "highlight",
    "highlight_many",
    "list_formatters",
    "list_languages",
    "profiled_highlight",
    "supports_formatter",
    "supports_language",
    "tokenize",
    "tokenize_many",
]


def content_hash(
    code: str,
    language: str,
    hl_lines: frozenset[int] | set[int] | list[int] | None = None,
    show_linenos: bool = False,
) -> str:
    """Compute deterministic hash for (code, language, hl_lines, show_linenos) for cache keys.

    Use for block-level caching: same inputs always yield same hash.
    No normalization — whitespace changes produce different hashes (correct
    for cache invalidation).

    Args:
        code: Source code string.
        language: Language identifier.
        hl_lines: Optional set of 1-based line numbers to highlight.
        show_linenos: Whether line numbers are shown.

    Returns:
        64-character hex digest (SHA-256).

    Example:
        >>> h = content_hash("def foo(): pass", "python")
        >>> len(h)
        64
        >>> content_hash("def foo(): pass", "python") == h
        True
        >>> content_hash("x", "py", hl_lines=frozenset({1, 3}))
        ...
    """
    parts: list[str] = [language, code]
    if hl_lines:
        parts.append(",".join(str(i) for i in sorted(hl_lines)))
    if show_linenos:
        parts.append("linenos")
    payload = "\0".join(parts).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _validate_range(code: str, start: int, end: int | None) -> tuple[int, int]:
    """Validate and normalize start/end range for code slicing.

    Args:
        code: The source string.
        start: Starting index (must be >= 0 and <= len(code)).
        end: Ending index (must be >= start and <= len(code)), or None for end of string.

    Returns:
        Tuple of (start, end) with end resolved to an integer.

    Raises:
        ValueError: If start or end is out of range.
    """
    length = len(code)
    if end is None:
        end = length
    if start < 0 or start > length:
        raise ValueError(f"start={start} out of range for code of length {length}")
    if end < start or end > length:
        raise ValueError(f"end={end} out of range (start={start}, length={length})")
    return start, end


def highlight(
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
) -> str:
    """Highlight source code and return formatted output.

    This is the primary high-level API for syntax highlighting.
    Thread-safe and suitable for concurrent use.

    All lexers are hand-written state machines with O(n) guaranteed
    performance and zero ReDoS vulnerability.

    Args:
        code: The source code to highlight.
        language: Language name or alias (e.g., 'python', 'py', 'js').
        formatter: Formatter name ('html', 'terminal', 'null') or instance.
        hl_lines: Optional set of 1-based line numbers to highlight.
        show_linenos: If True, include line numbers in output.
        css_class: Base CSS class for the code container (HTML only).
            Defaults to "rosettes" for semantic style, "highlight" for pygments.
        css_class_style: Class naming style (HTML only):
            - "semantic" (default): Uses readable classes like .syntax-function
            - "semantic-hybrid": Role + token-type classes
              (e.g. .syntax-function .syntax-name-builtin)
            - "pygments": Uses Pygments-compatible classes like .nf
        start: Starting index in the source string.
        end: Optional ending index in the source string.

    Returns:
        Formatted string with syntax-highlighted code.

    Raises:
        LookupError: If the language or formatter is not supported.
        ValueError: If start/end are out of range.

    Example:
        >>> html = highlight("print('hello')", "python")
        >>> "rosettes" in html
        True

        >>> # Use terminal output
        >>> ansi = highlight("print('hello')", "python", formatter="terminal")
        >>> "\\033[" in ansi
        True
    """
    start, end = _validate_range(code, start, end)
    lexer = get_lexer(language)
    canonical_language = lexer.name

    # Resolve formatter
    formatter_inst = get_formatter(formatter) if isinstance(formatter, str) else formatter

    # Determine container class based on style
    if css_class is None:
        css_class = (
            "rosettes" if css_class_style in ("semantic", "semantic-hybrid") else "highlight"
        )

    # Profiling: check if accumulator is active (None check = zero overhead when disabled)
    acc = get_accumulator()

    # Fast path: all formatters implement format_string_fast via protocol
    # Requires: no line numbers, no highlighted lines
    if not hl_lines and not show_linenos:
        # Apply HTML-specific configuration if it's an HtmlFormatter
        if (
            isinstance(formatter_inst, HtmlFormatter)
            and formatter_inst.css_class_style != css_class_style
        ):
            formatter_inst = HtmlFormatter(css_class_style=css_class_style)

        format_config = FormatConfig(css_class=css_class, data_language=canonical_language)

        if acc is not None:
            t0 = _perf_counter()
            tokens = lexer.tokenize_fast(code, start=start, end=end)
            t1 = _perf_counter()
            result = formatter_inst.format_string_fast(tokens, format_config)
            t2 = _perf_counter()
            acc.record(
                language=canonical_language,
                lexer_ms=(t1 - t0) * 1000,
                formatter_ms=(t2 - t1) * 1000,
                total_ms=(t2 - t0) * 1000,
                code_length=end - start,
            )
            return result

        return formatter_inst.format_string_fast(
            lexer.tokenize_fast(code, start=start, end=end), format_config
        )

    # Slow path: for line highlighting, line numbers, or formatters without fast path
    format_config = FormatConfig(css_class=css_class, data_language=canonical_language)
    hl_config = HighlightConfig(
        hl_lines=frozenset(hl_lines) if hl_lines else frozenset(),
        show_linenos=show_linenos,
        css_class=css_class,
    )

    # Re-instantiate HtmlFormatter with slow-path config if needed
    if isinstance(formatter_inst, HtmlFormatter) and (
        formatter_inst.config != hl_config or formatter_inst.css_class_style != css_class_style
    ):
        formatter_inst = HtmlFormatter(config=hl_config, css_class_style=css_class_style)

    if acc is not None:
        t0 = _perf_counter()
        tokens = list(lexer.tokenize(code, start=start, end=end))
        t1 = _perf_counter()
        result = "".join(formatter_inst.format(iter(tokens), config=format_config))
        t2 = _perf_counter()
        acc.record(
            language=canonical_language,
            lexer_ms=(t1 - t0) * 1000,
            formatter_ms=(t2 - t1) * 1000,
            total_ms=(t2 - t0) * 1000,
            code_length=end - start,
        )
        return result

    return "".join(
        formatter_inst.format(lexer.tokenize(code, start=start, end=end), config=format_config)
    )


def tokenize(
    code: str,
    language: str,
    start: int = 0,
    end: int | None = None,
) -> list[Token]:
    """Tokenize source code without formatting.

    Useful for analysis, custom formatting, or testing.
    Thread-safe.

    All lexers are hand-written state machines with O(n) guaranteed
    performance and zero ReDoS vulnerability.

    Args:
        code: The source code to tokenize.
        language: Language name or alias.
        start: Starting index in the source string.
        end: Optional ending index in the source string.

    Returns:
        List of Token objects.

    Raises:
        LookupError: If the language is not supported.
        ValueError: If start/end are out of range.

    Example:
        >>> tokens = tokenize("x = 1", "python")
        >>> tokens[0].type
        <TokenType.NAME: 'n'>
    """
    start, end = _validate_range(code, start, end)
    lexer = get_lexer(language)
    return list(lexer.tokenize(code, start=start, end=end))


# =============================================================================
# Parallel API (3.14t Free-Threading Optimized)
# =============================================================================


@dataclass(frozen=True, slots=True)
class HighlightItem:
    """Item for highlight_many() with optional line highlighting.

    Use for blocks that need hl_lines or show_linenos. Simple (code, lang)
    tuples remain supported for backward compatibility.
    """

    code: str
    language: str
    hl_lines: frozenset[int] | None = None
    show_linenos: bool = False


HighlightItemInput = tuple[str, str] | HighlightItem


def _normalize_highlight_item(
    item: HighlightItemInput,
) -> tuple[str, str, frozenset[int] | None, bool]:
    """Normalize item to (code, language, hl_lines, show_linenos)."""
    if isinstance(item, tuple):
        code, lang = item
        return code, lang, None, False
    return (
        item.code,
        item.language,
        item.hl_lines,
        item.show_linenos,
    )


def highlight_many(
    items: Iterable[HighlightItemInput],
    *,
    formatter: str | Formatter = "html",
    max_workers: int | None = None,
    css_class_style: Literal["semantic", "pygments", "semantic-hybrid"] = "semantic",
) -> list[str]:
    """Highlight multiple code blocks in parallel.

    This is the recommended way to highlight many code blocks concurrently.
    On Python 3.14t (free-threaded), this provides true parallelism.
    On GIL Python, it still provides benefits via I/O overlapping.

    Thread-safe by design: each lexer uses only local variables.

    Args:
        items: Iterable of (code, language) tuples or HighlightItem instances.
            HighlightItem supports hl_lines and show_linenos.
        formatter: Formatter name or instance.
        max_workers: Maximum number of threads. Defaults to min(4, CPU count),
            which benchmarking shows to be optimal.
        css_class_style: Class naming style (HTML only).

    Returns:
        List of formatted strings in the same order as input.

    Example:
        >>> blocks = [
        ...     ("def foo(): pass", "python"),
        ...     ("const x = 1;", "javascript"),
        ... ]
        >>> results = highlight_many(blocks)
        >>> len(results)
        2

        >>> # With line highlighting
        >>> items = [
        ...     HighlightItem("x = 1", "python", hl_lines=frozenset({1})),
        ... ]
        >>> results = highlight_many(items)
    """
    items_list = list(items)

    if not items_list:
        return []

    # For small batches, sequential is faster (thread overhead)
    if len(items_list) < 8:
        return [
            _highlight_one_normalized(
                _normalize_highlight_item(it),
                formatter=formatter,
                css_class_style=css_class_style,
            )
            for it in items_list
        ]

    def _highlight_one(item: HighlightItemInput) -> str:
        return _highlight_one_normalized(
            _normalize_highlight_item(item),
            formatter=formatter,
            css_class_style=css_class_style,
        )

    # Optimal worker count based on benchmarking: 4 workers is sweet spot
    if max_workers is None:
        max_workers = min(4, os.cpu_count() or 4)

    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        return list(executor.map(_highlight_one, items_list))


def _highlight_one_normalized(
    normalized: tuple[str, str, frozenset[int] | None, bool],
    *,
    formatter: str | Formatter = "html",
    css_class_style: Literal["semantic", "pygments", "semantic-hybrid"] = "semantic",
) -> str:
    """Highlight a single block from normalized (code, lang, hl_lines, show_linenos)."""
    code, language, hl_lines, show_linenos = normalized
    return highlight(
        code,
        language,
        formatter=formatter,
        hl_lines=hl_lines,
        show_linenos=show_linenos,
        css_class_style=css_class_style,
    )


def tokenize_many(
    items: Iterable[tuple[str, str]],
    *,
    max_workers: int | None = None,
) -> list[list[Token]]:
    """Tokenize multiple code blocks in parallel.

    Similar to highlight_many() but returns raw tokens instead of HTML.
    Useful for analysis, custom formatting, or when you need token data.

    Thread-safe by design: each lexer uses only local variables.

    Args:
        items: Iterable of (code, language) tuples.
        max_workers: Maximum number of threads. Defaults to min(4, CPU count).

    Returns:
        List of token lists in the same order as input.

    Example:
        >>> blocks = [
        ...     ("x = 1", "python"),
        ...     ("let y = 2;", "javascript"),
        ... ]
        >>> results = tokenize_many(blocks)
        >>> len(results)
        2
        >>> results[0][0].type
        <TokenType.NAME: 'n'>
    """
    items_list = list(items)

    if not items_list:
        return []

    # For small batches, sequential is faster
    if len(items_list) < 8:
        return [tokenize(code, lang) for code, lang in items_list]

    def _tokenize_one(item: tuple[str, str]) -> list[Token]:
        code, language = item
        return tokenize(code, language)

    # Optimal worker count based on benchmarking
    if max_workers is None:
        max_workers = min(4, os.cpu_count() or 4)

    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        return list(executor.map(_tokenize_one, items_list))


# Free-threading declaration (PEP 703)
def __getattr__(name: str) -> object:
    """Module-level getattr for free-threading declaration.

    This allows Python to query whether this module is safe for
    free-threaded execution without enabling the GIL.
    """
    if name == "_Py_mod_gil":
        # Signal: this module is safe for free-threading
        # 0 = Py_MOD_GIL_NOT_USED
        return 0
    raise AttributeError(f"module 'rosettes' has no attribute {name!r}")
