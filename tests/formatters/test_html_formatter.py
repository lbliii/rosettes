"""Tests for HTML formatter output correctness."""

from __future__ import annotations

import pytest

from rosettes import Token, TokenType, highlight
from rosettes._config import FormatConfig, HighlightConfig
from rosettes.formatters import HtmlFormatter


class TestHtmlFormatterBasics:
    """Test basic HTML formatter functionality."""

    def test_semantic_class_output(self) -> None:
        """Semantic mode should use .syntax-* classes."""
        formatter = HtmlFormatter(css_class_style="semantic")
        tokens = [Token(TokenType.KEYWORD, "def", 1, 1)]

        html = formatter.format_string(iter(tokens), FormatConfig())

        assert 'class="syntax-' in html

    def test_pygments_class_output(self) -> None:
        """Pygments mode should use short classes like .k, .nf."""
        formatter = HtmlFormatter(css_class_style="pygments")
        tokens = [Token(TokenType.KEYWORD, "def", 1, 1)]

        html = formatter.format_string(iter(tokens), FormatConfig())

        assert 'class="k"' in html

    def test_wrapper_class_semantic(self) -> None:
        """Semantic mode should use 'rosettes' wrapper class."""
        html = highlight("def foo(): pass", "python", css_class_style="semantic")
        assert 'class="rosettes"' in html

    def test_wrapper_class_pygments(self) -> None:
        """Pygments mode should use 'highlight' wrapper class."""
        html = highlight("def foo(): pass", "python", css_class_style="pygments")
        assert 'class="highlight"' in html

    def test_semantic_hybrid_emits_both_role_and_token_type(self) -> None:
        """semantic-hybrid mode should emit both role and token-type classes."""
        html = highlight("print(x)", "python", css_class_style="semantic-hybrid")
        assert "syntax-function" in html
        assert "syntax-name-builtin" in html
        assert "syntax-variable" in html
        assert "syntax-name" in html

    def test_hybrid_prefix_is_local_to_each_stream(self) -> None:
        """Two streams from one formatter can interleave without sharing prefixes."""
        formatter = HtmlFormatter(css_class_style="semantic-hybrid")
        tokens = [(TokenType.NAME_BUILTIN, "print"), (TokenType.GENERIC, "<&")]
        left = formatter.format_fast(iter(tokens), FormatConfig(class_prefix="a-", wrap_code=False))
        right = formatter.format_fast(
            iter(tokens), FormatConfig(class_prefix="b-", wrap_code=False)
        )
        assert next(left) == '<span class="a-syntax-function a-syntax-name-builtin">'
        assert next(right) == '<span class="b-syntax-function b-syntax-name-builtin">'
        for stream, prefix in ((left, "a-"), (right, "b-")):
            assert list(stream) == [
                "print",
                "</span>",
                f'<span class="{prefix}syntax-generic">',
                "&lt;&amp;",
                "</span>",
            ]

    def test_hybrid_highlighted_line_preserves_span_chunks(self) -> None:
        formatter = HtmlFormatter(
            config=HighlightConfig(hl_lines=frozenset({1})),
            css_class_style="semantic-hybrid",
        )
        tokens = [Token(TokenType.STRING, "abc"), Token(TokenType.WHITESPACE, " ")]
        assert list(formatter.format(iter(tokens), FormatConfig(wrap_code=False))) == [
            '<span class="hll">',
            '<span class="syntax-string syntax-string">',
            "abc",
            "</span>",
            " ",
            "</span>",
        ]

    def test_wrapper_class_semantic_hybrid(self) -> None:
        """semantic-hybrid mode should use 'rosettes' wrapper class."""
        html = highlight("x = 1", "python", css_class_style="semantic-hybrid")
        assert 'class="rosettes"' in html

    def test_format_fast_yields_three_chunks_per_spanned_token(self) -> None:
        """format_fast() keeps the open / escaped value / close streaming contract."""
        formatter = HtmlFormatter(css_class_style="semantic")
        tokens = [
            (TokenType.KEYWORD, "def"),
            (TokenType.WHITESPACE, " "),
            (TokenType.STRING, "<&\"'>"),
        ]
        chunks = list(formatter.format_fast(iter(tokens), FormatConfig(wrap_code=False)))

        assert chunks == [
            '<span class="syntax-control">',
            "def",
            "</span>",
            " ",
            '<span class="syntax-string">',
            "&lt;&amp;&quot;&#x27;&gt;",
            "</span>",
        ]

    @pytest.mark.parametrize("css_class_style", ["semantic", "pygments", "semantic-hybrid"])
    @pytest.mark.parametrize("class_prefix", ["", "tok-"])
    @pytest.mark.parametrize("wrap_code", [True, False])
    @pytest.mark.parametrize("data_language", [None, "python"])
    def test_format_string_fast_matches_joined_format_fast(
        self,
        css_class_style: str,
        class_prefix: str,
        wrap_code: bool,
        data_language: str | None,
    ) -> None:
        """format_string_fast() is byte-identical to joining format_fast()."""
        formatter = HtmlFormatter(css_class_style=css_class_style)
        tokens = [
            (TokenType.KEYWORD, "def"),
            (TokenType.WHITESPACE, " "),
            (TokenType.NAME_FUNCTION, "greet"),
            (TokenType.PUNCTUATION, "("),
            (TokenType.TEXT, "<>&\"'"),
            (TokenType.PUNCTUATION, ")"),
            (TokenType.WHITESPACE, "\n"),
            (TokenType.STRING, '"hi"'),
        ]
        config = FormatConfig(
            class_prefix=class_prefix,
            wrap_code=wrap_code,
            data_language=data_language,
            css_class="rosettes" if css_class_style != "pygments" else "highlight",
        )

        streamed = "".join(formatter.format_fast(iter(tokens), config))
        joined = formatter.format_string_fast(iter(tokens), config)

        assert joined == streamed
        assert "&lt;&gt;&amp;&quot;&#x27;" in joined


class TestHtmlFormatterLineHighlighting:
    """Test line highlighting functionality."""

    def test_line_highlighting_single(self) -> None:
        """hl_lines should add .hll class to specified lines."""
        code = "line1\nline2\nline3"
        html = highlight(code, "python", hl_lines={2})

        assert 'class="hll"' in html
        # Only line 2 should be highlighted
        assert html.count('class="hll"') == 1

    def test_line_highlighting_multiple(self) -> None:
        """Multiple lines should be highlighted."""
        code = "line1\nline2\nline3\nline4"
        html = highlight(code, "python", hl_lines={1, 3})

        assert 'class="hll"' in html
        assert html.count('class="hll"') == 2

    def test_line_highlighting_out_of_range(self) -> None:
        """Out-of-range line numbers should not cause errors."""
        code = "line1\nline2"
        html = highlight(code, "python", hl_lines={10})
        # Should not crash, may or may not highlight
        assert isinstance(html, str)


class TestHtmlFormatterLineNumbers:
    """Test line number functionality."""

    def test_show_linenos(self) -> None:
        """show_linenos should add line numbers."""
        code = "line1\nline2\nline3"
        html_on = highlight(code, "python", show_linenos=True)
        html_off = highlight(code, "python", show_linenos=False)

        assert html_on != html_off
        assert html_on.count('<span class="lineno">') == 3
        assert '<span class="lineno">1</span>' in html_on
        assert '<span class="lineno">2</span>' in html_on
        assert '<span class="lineno">3</span>' in html_on
        assert '<span class="lineno">' not in html_off
        assert 'class="lineno"' not in html_off

    def test_show_linenos_with_hl_lines(self) -> None:
        """Line numbers and highlighted lines should both appear."""
        html = highlight("line1\nline2\nline3", "python", show_linenos=True, hl_lines={2})
        assert '<span class="lineno">2</span>' in html
        assert 'class="hll"' in html
        assert html.count('<span class="lineno">') == 3


class TestHtmlFormatterEmptyHandling:
    """Test empty/whitespace handling."""

    def test_empty_code(self) -> None:
        """Empty code should not raise errors."""
        html = highlight("", "python")
        assert isinstance(html, str)
        assert len(html) > 0  # Should have wrapper

    def test_whitespace_only(self) -> None:
        """Whitespace-only code should not raise errors."""
        html = highlight("   \n   ", "python")
        assert isinstance(html, str)


class TestHtmlFormatterDataAttributes:
    """Test data attributes in output."""

    def test_data_language_attribute(self) -> None:
        """Output should include data-language attribute."""
        html = highlight("def foo(): pass", "python")
        assert 'data-language="python"' in html

    def test_data_language_with_alias(self) -> None:
        """Aliases should resolve to canonical name in data-language."""
        html = highlight("def foo(): pass", "py")
        assert 'data-language="python"' in html
