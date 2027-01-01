"""HTML formatter for Rosettes.

Generates HTML output with semantic or Pygments-compatible CSS classes.
Thread-safe by design — no mutable shared state.

**Features:**

- Dual CSS class output: semantic (.syntax-function) or Pygments (.nf)
- CSS custom properties for runtime theming
- Line highlighting (hl_lines parameter)
- Line numbers (show_linenos parameter)
- Streaming output (generator-based)

**Design Philosophy:**

The HTML formatter is optimized for the common case while supporting
advanced features when needed:

1. **Fast path**: `format_fast()` for simple highlighting (~50µs/block)
2. **Slow path**: `format()` for line highlighting, line numbers
3. **Immutable**: Frozen dataclass ensures thread-safety
4. **Streaming**: Yields chunks for memory-efficient processing

**CSS Class Styles:**

- **semantic** (default): Human-readable class names like `.syntax-function`,
  `.syntax-keyword`. Better for custom themes and debugging.
- **pygments**: Pygments-compatible names like `.nf`, `.k`. Works with
  existing Pygments CSS themes.

**Performance Optimizations:**

1. Fast path when no line highlighting needed
2. Pre-computed escape table (C-level `str.translate`)
3. Pre-built span templates (avoid f-string in loop)
4. Single lookup per token, including in hybrid mode
5. Streaming output (generator, no intermediate list)

Benchmarks (100-line Python file):

- `format_fast()`: ~50µs
- `format()` with hl_lines: ~80µs
- `format()` with line numbers: ~100µs

**Common Mistakes:**

```python
# ❌ WRONG: Calling format() and ignoring streaming
html = ""
for chunk in formatter.format(tokens):
    html += chunk  # O(n²) string concatenation

# ✅ CORRECT: Use format_string() or join()
html = formatter.format_string(tokens)
# or
html = "".join(formatter.format(tokens))
```

**See Also:**

- `rosettes.formatters.terminal`: ANSI terminal output formatter
- `rosettes.formatters.null`: No-op formatter for testing
- `rosettes.themes`: CSS generation for HTML themes
- `rosettes._escape`: HTML entity escaping for token text and attribute values
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from functools import cache
from types import MappingProxyType
from typing import Literal

from rosettes._config import FormatConfig, HighlightConfig
from rosettes._escape import _ESCAPE_TABLE, escape_html
from rosettes._types import Token, TokenType
from rosettes.themes._mapping import ROLE_MAPPING
from rosettes.themes._roles import SyntaxRole

__all__ = ["HtmlFormatter"]

CssClassStyle = Literal["semantic", "pygments", "semantic-hybrid"]

# Pre-compute token types that don't need spans
_NO_SPAN_TYPES = frozenset({TokenType.TEXT, TokenType.WHITESPACE})

# TokenType -> syntax-{name} for hybrid mode (e.g. NAME_BUILTIN -> syntax-name-builtin)
_TOKEN_TYPE_CLASS: dict[TokenType, str] = {
    tt: f"syntax-{tt.name.lower().replace('_', '-')}"
    for tt in TokenType
    if tt not in _NO_SPAN_TYPES
}

# Semantic class names for roles
_SEMANTIC_CLASS: dict[SyntaxRole, str] = {
    SyntaxRole.CONTROL_FLOW: "syntax-control",
    SyntaxRole.DECLARATION: "syntax-declaration",
    SyntaxRole.IMPORT: "syntax-import",
    SyntaxRole.STRING: "syntax-string",
    SyntaxRole.DOCSTRING: "syntax-docstring",
    SyntaxRole.NUMBER: "syntax-number",
    SyntaxRole.BOOLEAN: "syntax-boolean",
    SyntaxRole.TYPE: "syntax-type",
    SyntaxRole.FUNCTION: "syntax-function",
    SyntaxRole.VARIABLE: "syntax-variable",
    SyntaxRole.CONSTANT: "syntax-constant",
    SyntaxRole.COMMENT: "syntax-comment",
    SyntaxRole.ERROR: "syntax-error",
    SyntaxRole.WARNING: "syntax-warning",
    SyntaxRole.ADDED: "syntax-added",
    SyntaxRole.REMOVED: "syntax-removed",
    SyntaxRole.TEXT: "",
    SyntaxRole.MUTED: "syntax-muted",
    SyntaxRole.PUNCTUATION: "syntax-punctuation",
    SyntaxRole.OPERATOR: "syntax-operator",
    SyntaxRole.ATTRIBUTE: "syntax-attribute",
    SyntaxRole.NAMESPACE: "syntax-namespace",
    SyntaxRole.TAG: "syntax-tag",
    SyntaxRole.REGEX: "syntax-regex",
    SyntaxRole.ESCAPE: "syntax-escape",
}

_SPAN_CLOSE = "</span>"


def _escape_attr(value: str) -> str:
    """Escape a value interpolated into a double-quoted HTML attribute."""
    return escape_html(value)


def _wrap_open(container: str, data_language: str | None) -> str:
    """Return the opening wrapper tags with escaped attribute values."""
    class_attr = _escape_attr(container)
    if data_language:
        return (
            f'<div class="{class_attr}" data-language="{_escape_attr(data_language)}"><pre><code>'
        )
    return f'<div class="{class_attr}"><pre><code>'


def _span_open(token_type: TokenType, style: CssClassStyle, prefix: str) -> str | None:
    """Resolve a token's opening tag, including both classes in hybrid mode."""
    if token_type in _NO_SPAN_TYPES:
        return None
    if style not in ("semantic", "semantic-hybrid"):
        return f'<span class="{prefix}{token_type.value}">'

    role = ROLE_MAPPING.get(token_type, SyntaxRole.TEXT)
    role_class = _SEMANTIC_CLASS.get(role)
    if style == "semantic-hybrid":
        token_class = _TOKEN_TYPE_CLASS[token_type]
        classes = f"{prefix}{token_class}"
        if role_class:
            classes = f"{prefix}{role_class} {classes}"
        return f'<span class="{classes}">'
    return f'<span class="{prefix}{role_class}">' if role_class else None


# All workers share these read-only lookups. No code or user prefixes are retained.
_STYLES: tuple[CssClassStyle, ...] = ("semantic", "semantic-hybrid", "pygments")
_SPANS = MappingProxyType(
    {
        style: MappingProxyType({tt: _span_open(tt, style, "") for tt in TokenType})
        for style in _STYLES
    }
)


def _span_lookup(style: CssClassStyle, prefix: str) -> Callable[[TokenType], str | None]:
    if not prefix:
        return _SPANS.get(style, _SPANS["pygments"]).get

    # Escape once per render. Prefixed tags are built only for types encountered.
    escaped_prefix = _escape_attr(prefix)

    @cache
    def prefixed(token_type: TokenType) -> str | None:
        return _span_open(token_type, style, escaped_prefix)

    return prefixed


@dataclass(frozen=True, slots=True)
class HtmlFormatter:
    """HTML formatter with streaming output.

    To mark one line in a code sample, see the
    [custom line class example](https://lbliii.github.io/rosettes/docs/formatters/html/#advanced-configuration).

    Thread-safe: all state is immutable or local to method calls.
    Instances are frozen dataclasses and can be safely shared across threads.

    Attributes:
        config: Highlight configuration for line highlighting, line numbers.
        css_class_style: "semantic" for .syntax-* or "pygments" for .k, .nf

    Example:
        >>> from rosettes import get_lexer, HtmlFormatter
        >>> lexer = get_lexer("python")
        >>> formatter = HtmlFormatter(css_class_style="semantic")
        >>> tokens = lexer.tokenize("def foo(): pass")
        >>> html = formatter.format_string(tokens)
        >>> "syntax-declaration" in html
        True

    Example (line highlighting):
        >>> from rosettes._config import HighlightConfig
        >>> config = HighlightConfig(hl_lines=frozenset({1, 3}))
        >>> formatter = HtmlFormatter(config=config)

    Output Structure:
        <div class="rosettes" data-language="python">
          <pre><code>
            <span class="syntax-keyword">def</span> ...
          </code></pre>
        </div>

    Note:
        For most use cases, use the high-level rosettes.highlight() function
        instead of instantiating HtmlFormatter directly.
    """

    config: HighlightConfig = field(default_factory=HighlightConfig)
    css_class_style: CssClassStyle = "semantic"

    @property
    def name(self) -> str:
        return "html"

    @property
    def container_class(self) -> str:
        """Get the container CSS class based on style."""
        return (
            "rosettes" if self.css_class_style in ("semantic", "semantic-hybrid") else "highlight"
        )

    def format_fast(
        self,
        tokens: Iterator[tuple[TokenType, str]],
        config: FormatConfig | None = None,
    ) -> Iterator[str]:
        """Ultra-fast formatting without line highlighting.

        Uses role-based class names for semantic mode.

        Optimizations:
            - Pre-built span templates (no f-string per token)
            - Direct dict lookup (O(1))
            - Minimal branching in hot path
        """
        if config is None:
            config = FormatConfig()

        span_open = _span_lookup(self.css_class_style, config.class_prefix)
        escape_table = _ESCAPE_TABLE
        container = config.css_class if config.css_class else self.container_class

        span_close = _SPAN_CLOSE

        # Opening tags
        if config.wrap_code:
            yield _wrap_open(container, config.data_language)

        for token_type, value in tokens:
            template = span_open(token_type)
            escaped = value.translate(escape_table)
            if template:
                yield template
                yield escaped
                yield span_close
            else:
                yield escaped

        # Closing tags
        if config.wrap_code:
            yield "</code></pre></div>"

    def format(
        self,
        tokens: Iterator[Token],
        config: FormatConfig | None = None,
    ) -> Iterator[str]:
        """Format tokens as HTML with streaming output.

        Dispatches to the fast path when no line highlighting or line numbers
        are needed, otherwise delegates to the line-number or hl_lines path.
        """
        if config is None:
            config = FormatConfig()

        # Fast path: no line highlighting or line numbers
        if not self.config.hl_lines and not self.config.show_linenos:
            fast_tokens = ((t.type, t.value) for t in tokens)
            yield from self.format_fast(fast_tokens, config)
            return

        # Slow path: line numbers need their own pass so each source line
        # can start with a `.lineno` span. Line highlighting keeps the
        # original streaming path when numbers are off.
        if self.config.show_linenos:
            yield from self._format_with_linenos(tokens, config)
            return

        yield from self._format_with_hl_lines(tokens, config)

    def _lineno_span(self, line: int, width: int, lineno_class: str) -> str:
        """Return the line-number span documented for `.lineno` styling."""
        label = str(line).rjust(width)
        return f'<span class="{lineno_class}">{label}</span>'

    def _format_with_hl_lines(
        self,
        tokens: Iterator[Token],
        config: FormatConfig,
    ) -> Iterator[str]:
        """Format tokens with line highlighting support.

        Handles span open/close around highlighted lines, newline tracking,
        and token formatting. Called only when hl_lines is non-empty.
        """
        hl_lines = self.config.hl_lines
        span_open = _span_lookup(self.css_class_style, config.class_prefix)
        container = config.css_class if config.css_class else self.container_class

        # Cache hot-path lookups
        escape = escape_html
        hl_span_open = f'<span class="{_escape_attr(self.config.hl_line_class)}">'
        span_close = _SPAN_CLOSE

        if config.wrap_code:
            yield _wrap_open(container, config.data_language)

        current_line = 1
        in_hl = current_line in hl_lines

        if in_hl:
            yield hl_span_open

        for token in tokens:
            # Handle line transitions
            while current_line < token.line:
                if in_hl:
                    yield span_close
                yield "\n"
                current_line += 1
                in_hl = current_line in hl_lines
                if in_hl:
                    yield hl_span_open

            # Format token
            escaped = escape(token.value)
            template = span_open(token.type)
            if template:
                yield template
                yield escaped
                yield span_close
            else:
                yield escaped

            # Track embedded newlines
            value = token.value
            nl_idx = value.find("\n")
            if nl_idx >= 0:
                if in_hl:
                    yield span_close
                # Count newlines without second scan
                newlines = value.count("\n", nl_idx)
                for _ in range(newlines):
                    current_line += 1
                    in_hl = current_line in hl_lines
                if in_hl:
                    yield hl_span_open

        if in_hl:
            yield span_close

        if config.wrap_code:
            yield "</code></pre></div>"

    def _format_with_linenos(
        self,
        tokens: Iterator[Token],
        config: FormatConfig,
    ) -> Iterator[str]:
        """Format tokens with line numbers and optional line highlighting.

        Each source line starts with `<span class="lineno">` (or the
        configured `lineno_class`), matching the documented CSS hook.
        """
        token_list = list(tokens)
        hl_lines = self.config.hl_lines
        span_open = _span_lookup(self.css_class_style, config.class_prefix)
        container = config.css_class if config.css_class else self.container_class

        escape = escape_html
        hl_span_open = f'<span class="{_escape_attr(self.config.hl_line_class)}">'
        lineno_class = _escape_attr(self.config.lineno_class)
        span_close = _SPAN_CLOSE

        last_line = 1
        if token_list:
            last_token = token_list[-1]
            last_line = last_token.line + last_token.value.count("\n")
        lineno_width = len(str(last_line))

        if config.wrap_code:
            yield _wrap_open(container, config.data_language)

        current_line = 1
        in_hl = current_line in hl_lines

        yield self._lineno_span(current_line, lineno_width, lineno_class)
        if in_hl:
            yield hl_span_open

        def emit_piece(token_type: TokenType, piece: str) -> Iterator[str]:
            if not piece:
                return
            escaped = escape(piece)
            template = span_open(token_type)
            if template:
                yield template
                yield escaped
                yield span_close
            else:
                yield escaped

        for token in token_list:
            while current_line < token.line:
                if in_hl:
                    yield span_close
                yield "\n"
                current_line += 1
                in_hl = current_line in hl_lines
                yield self._lineno_span(current_line, lineno_width, lineno_class)
                if in_hl:
                    yield hl_span_open

            parts = token.value.split("\n")
            for index, part in enumerate(parts):
                if index > 0:
                    if in_hl:
                        yield span_close
                    yield "\n"
                    current_line += 1
                    in_hl = current_line in hl_lines
                    yield self._lineno_span(current_line, lineno_width, lineno_class)
                    if in_hl:
                        yield hl_span_open
                yield from emit_piece(token.type, part)

        if in_hl:
            yield span_close

        if config.wrap_code:
            yield "</code></pre></div>"

    def format_string(
        self,
        tokens: Iterator[Token],
        config: FormatConfig | None = None,
    ) -> str:
        return "".join(self.format(tokens, config))

    def format_string_fast(
        self,
        tokens: Iterator[tuple[TokenType, str]],
        config: FormatConfig | None = None,
    ) -> str:
        """Format tokens as a single HTML string without streaming chunks.

        Builds the same markup as ``"".join(self.format_fast(tokens, config))``
        by appending escaped token values to a local parts list.
        """
        if config is None:
            config = FormatConfig()

        span_open = _span_lookup(self.css_class_style, config.class_prefix)
        escape_table = _ESCAPE_TABLE
        span_close = _SPAN_CLOSE
        parts: list[str] = []
        append = parts.append

        if config.wrap_code:
            container = config.css_class if config.css_class else self.container_class
            append(_wrap_open(container, config.data_language))

        for token_type, value in tokens:
            template = span_open(token_type)
            escaped = value.translate(escape_table)
            if template:
                append(template)
                append(escaped)
                append(span_close)
            else:
                append(escaped)

        if config.wrap_code:
            append("</code></pre></div>")

        return "".join(parts)
