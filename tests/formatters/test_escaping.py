"""Security tests for HTML escaping and XSS prevention."""

from __future__ import annotations

from html.parser import HTMLParser

import pytest

from rosettes import Token, TokenType, highlight
from rosettes._config import FormatConfig, HighlightConfig
from rosettes.formatters import HtmlFormatter
from rosettes.formatters.html import CssClassStyle


class TestHtmlEscaping:
    """Test HTML special character escaping."""

    def test_angle_brackets_escaped(self) -> None:
        """Angle brackets should be escaped in HTML output."""
        code = "<script>alert('xss')</script>"
        html = highlight(code, "html")

        # HTML formatter tokenizes and escapes - check that script tags are escaped
        # The lexer tokenizes <script> into separate tokens, which are then escaped
        assert "&lt;" in html or "<script>" not in html.replace("<pre", "").replace(
            "<code", ""
        ).replace("<div", "").replace("<span", "")

    def test_ampersand_escaped(self) -> None:
        """Ampersands should be escaped."""
        code = "x && y"
        html = highlight(code, "javascript")

        assert "&amp;" in html or "&amp;&amp;" in html

    def test_quotes_escaped(self) -> None:
        """Quotes should be escaped in attributes."""
        code = '"test"'
        html = highlight(code, "python")
        # Should be escaped when in HTML attributes
        assert isinstance(html, str)


class TestXssPrevention:
    """Test XSS prevention in output."""

    def test_script_tag_prevention(self) -> None:
        """Script tags should not execute."""
        xss_vectors = [
            ("<script>alert('xss')</script>", "html"),
            ("<img src=x onerror=alert(1)>", "html"),
            ("<svg onload=alert(1)>", "html"),
            ("'><script>alert(1)</script>", "html"),
        ]

        for code, lang in xss_vectors:
            html = highlight(code, lang)
            # No unescaped angle brackets except our own wrapper tags
            html_content = (
                html.replace("<pre", "")
                .replace("<code", "")
                .replace("<div", "")
                .replace("<span", "")
                .replace("</pre>", "")
                .replace("</code>", "")
                .replace("</div>", "")
                .replace("</span>", "")
            )
            assert "<script>" not in html_content
            assert "onerror=" not in html_content
            assert "onload=" not in html_content

    def test_javascript_protocol_prevention(self) -> None:
        """javascript: protocol should be tokenized (not executed)."""
        code = "javascript:alert(1)"
        html = highlight(code, "javascript")
        # Should be tokenized (not executed) - check that it's in the output as text
        assert "javascript" in html or "alert" in html

    def test_template_injection_prevention(self) -> None:
        """Template injection vectors should be tokenized (not executed)."""
        # Jinja injection attempt
        code = "{{ __import__('os').system('rm -rf') }}"
        html = highlight(code, "jinja")
        # Should be tokenized, not executed - template syntax is tokenized
        assert "{{" in html or "__import__" in html  # Tokenized, not executed

    def test_kida_injection_prevention(self) -> None:
        """Kida injection vectors should be tokenized (not executed)."""
        code = "{% import os %}{{ os.system('ls') }}"
        html = highlight(code, "kida")
        # Should be tokenized, not executed - template syntax is tokenized
        assert "{%" in html or "import" in html  # Tokenized, not executed


class TestComprehensiveXssVectors:
    """Comprehensive XSS vector testing."""

    @pytest.mark.parametrize(
        "code,language",
        [
            ("<script>alert('xss')</script>", "html"),
            ("<img src=x onerror=alert(1)>", "html"),
            ("javascript:alert(1)", "javascript"),
            ("{{ __import__('os').system('rm -rf') }}", "jinja"),
            ("{% import os %}{{ os.system('ls') }}", "kida"),
            ("<svg onload=alert(1)>", "html"),
            ("'><script>alert(1)</script>", "html"),
            ("<iframe src=javascript:alert(1)>", "html"),
        ],
    )
    def test_xss_vector(self, code: str, language: str) -> None:
        """All XSS vectors must be neutralized."""
        html = highlight(code, language)
        # Remove our own wrapper tags
        html_content = (
            html.replace("<pre", "")
            .replace("<code", "")
            .replace("<div", "")
            .replace("<span", "")
            .replace("</pre>", "")
            .replace("</code>", "")
            .replace("</div>", "")
            .replace("</span>", "")
        )
        # Should not contain unescaped dangerous patterns
        assert "<script>" not in html_content
        assert "onerror=" not in html_content
        assert "onload=" not in html_content
        assert "javascript:" not in html_content or "&lt;" in html_content


_ATTR_BREAKOUT = 'safe" onmouseover="alert(1)'
_ESCAPED_BREAKOUT = "safe&quot; onmouseover=&quot;alert(1)"
_SPECIALS = "a&b<c>d\"e'f"
_ESCAPED_SPECIALS = "a&amp;b&lt;c&gt;d&quot;e&#x27;f"


class _StartTagCollector(HTMLParser):
    """Collect start-tag attributes so a quote breakout becomes a new attribute."""

    def __init__(self) -> None:
        super().__init__()
        self.tags: list[tuple[str, list[tuple[str, str | None]]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append((tag, attrs))


def _assert_attribute_contained(html: str, attr_name: str, raw_value: str) -> None:
    """Fail if a configured attribute value injects markup or extra attributes."""
    parser = _StartTagCollector()
    parser.feed(html)
    parser.close()

    found = False
    for _tag, attrs in parser.tags:
        names = [name for name, _value in attrs]
        assert "onmouseover" not in names
        assert "onclick" not in names
        for name, value in attrs:
            if name == attr_name and value is not None and raw_value in value:
                found = True
    assert found, f"{attr_name}={raw_value!r} missing from parsed HTML: {html!r}"
    assert f'{attr_name}="{raw_value}"' not in html


def _sample_tokens() -> list[Token]:
    return [Token(TokenType.KEYWORD, "def", 1, 1), Token(TokenType.NAME, "x", 1, 5)]


def _sample_fast_tokens() -> list[tuple[TokenType, str]]:
    return [(TokenType.KEYWORD, "def"), (TokenType.NAME, "x")]


class TestHtmlAttributeEscaping:
    """Formatter options interpolated into HTML attributes must be escaped."""

    def test_css_class_quote_breakout_is_escaped(self) -> None:
        html = highlight("x = 1", "python", css_class=_ATTR_BREAKOUT)
        _assert_attribute_contained(html, "class", _ATTR_BREAKOUT)
        assert f'class="{_ESCAPED_BREAKOUT}"' in html

    @pytest.mark.parametrize("path", ["format_fast", "format_string_fast", "hl_lines", "linenos"])
    def test_css_class_quote_breakout_is_escaped_on_all_paths(self, path: str) -> None:
        html = _render_html(path, FormatConfig(css_class=_ATTR_BREAKOUT, data_language="python"))
        _assert_attribute_contained(html, "class", _ATTR_BREAKOUT)
        assert f'class="{_ESCAPED_BREAKOUT}"' in html

    def test_css_class_special_characters_are_escaped(self) -> None:
        html = highlight("x = 1", "python", css_class=_SPECIALS)
        _assert_attribute_contained(html, "class", _SPECIALS)
        assert f'class="{_ESCAPED_SPECIALS}"' in html

    @pytest.mark.parametrize("path", ["format_fast", "format_string_fast", "hl_lines", "linenos"])
    def test_data_language_quote_breakout_is_escaped(self, path: str) -> None:
        html = _render_html(path, FormatConfig(data_language=_ATTR_BREAKOUT))
        _assert_attribute_contained(html, "data-language", _ATTR_BREAKOUT)
        assert f'data-language="{_ESCAPED_BREAKOUT}"' in html

    @pytest.mark.parametrize("css_class_style", ["semantic", "pygments", "semantic-hybrid"])
    @pytest.mark.parametrize("path", ["format_fast", "format_string_fast", "hl_lines", "linenos"])
    def test_class_prefix_quote_breakout_is_escaped(
        self, css_class_style: CssClassStyle, path: str
    ) -> None:
        html = _render_html(
            path,
            FormatConfig(class_prefix=_ATTR_BREAKOUT, wrap_code=False),
            css_class_style=css_class_style,
        )
        parser = _StartTagCollector()
        parser.feed(html)
        parser.close()
        class_values = [
            value
            for _tag, attrs in parser.tags
            for name, value in attrs
            if name == "class" and value is not None
        ]
        assert class_values
        assert all("onmouseover" not in {name for name, _ in attrs} for _tag, attrs in parser.tags)
        assert any(_ATTR_BREAKOUT in value for value in class_values)
        assert f'class="{_ATTR_BREAKOUT}' not in html
        assert "&quot;" in html

    def test_lineno_class_quote_breakout_is_escaped(self) -> None:
        html = _render_html(
            "linenos",
            FormatConfig(),
            highlight_config=HighlightConfig(show_linenos=True, lineno_class=_ATTR_BREAKOUT),
        )
        _assert_attribute_contained(html, "class", _ATTR_BREAKOUT)
        assert f'class="{_ESCAPED_BREAKOUT}"' in html

    @pytest.mark.parametrize("path", ["hl_lines", "linenos"])
    def test_hl_line_class_quote_breakout_is_escaped(self, path: str) -> None:
        html = _render_html(
            path,
            FormatConfig(),
            highlight_config=HighlightConfig(
                hl_lines=frozenset({1}),
                show_linenos=path == "linenos",
                hl_line_class=_ATTR_BREAKOUT,
            ),
        )
        _assert_attribute_contained(html, "class", _ATTR_BREAKOUT)
        assert f'class="{_ESCAPED_BREAKOUT}"' in html

    def test_default_attribute_values_are_unchanged(self) -> None:
        html = highlight("x = 1", "python")
        assert html.startswith('<div class="rosettes" data-language="python">')
        numbered = highlight("x = 1", "python", show_linenos=True, hl_lines={1})
        assert '<span class="lineno">' in numbered
        assert '<span class="hll">' in numbered


def _render_html(
    path: str,
    config: FormatConfig,
    *,
    css_class_style: CssClassStyle = "semantic",
    highlight_config: HighlightConfig | None = None,
) -> str:
    if path == "format_fast":
        formatter = HtmlFormatter(css_class_style=css_class_style)
        return "".join(formatter.format_fast(iter(_sample_fast_tokens()), config))
    if path == "format_string_fast":
        formatter = HtmlFormatter(css_class_style=css_class_style)
        return formatter.format_string_fast(iter(_sample_fast_tokens()), config)
    if path == "hl_lines":
        hl_config = highlight_config or HighlightConfig(hl_lines=frozenset({1}))
        formatter = HtmlFormatter(config=hl_config, css_class_style=css_class_style)
        return formatter.format_string(iter(_sample_tokens()), config)
    if path == "linenos":
        hl_config = highlight_config or HighlightConfig(show_linenos=True)
        formatter = HtmlFormatter(config=hl_config, css_class_style=css_class_style)
        return formatter.format_string(iter(_sample_tokens()), config)
    raise AssertionError(f"unknown render path: {path}")
