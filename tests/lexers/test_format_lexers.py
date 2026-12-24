"""Edge-case tests for format lexers (env, http, merge)."""

from __future__ import annotations

from rosettes import TokenType, get_lexer


class TestEnvLexer:
    """Edge cases for .env lexer."""

    def test_empty_input(self) -> None:
        lexer = get_lexer("env")
        tokens = list(lexer.tokenize(""))
        assert tokens == []

    def test_single_key_value_reconstructs(self) -> None:
        lexer = get_lexer("env")
        code = "KEY=value"
        tokens = list(lexer.tokenize(code))
        assert "".join(t.value for t in tokens) == code

    def test_export_prefix(self) -> None:
        lexer = get_lexer("env")
        code = "export FOO=bar"
        tokens = list(lexer.tokenize(code))
        types = [t.type for t in tokens]
        assert TokenType.KEYWORD in types
        assert "".join(t.value for t in tokens) == code

    def test_empty_value(self) -> None:
        lexer = get_lexer("env")
        code = "EMPTY="
        tokens = list(lexer.tokenize(code))
        assert "".join(t.value for t in tokens) == code

    def test_comment_only(self) -> None:
        lexer = get_lexer("env")
        code = "# comment"
        tokens = list(lexer.tokenize(code))
        assert any(t.type == TokenType.COMMENT_SINGLE for t in tokens)
        assert "".join(t.value for t in tokens) == code

    def test_nbsp_is_preserved(self) -> None:
        """U+00A0 must remain in the concatenated token values."""
        lexer = get_lexer("env")
        for code in ("\u00a0", "KEY=value\u00a0", "KEY=\u00a0value", " \u00a0 "):
            tokens = list(lexer.tokenize(code))
            assert "".join(t.value for t in tokens) == code

    def test_line_separator_is_preserved(self) -> None:
        """U+2028 must remain in the concatenated token values."""
        lexer = get_lexer("env")
        for code in ("\u2028", "KEY=value\u2028", "KEY\u2028=value"):
            tokens = list(lexer.tokenize(code))
            assert "".join(t.value for t in tokens) == code

    def test_control_whitespace_is_preserved(self) -> None:
        """Control characters stripped by str.rstrip() must still round-trip."""
        lexer = get_lexer("env")
        for code in ("\r", "\x0b", "\x0c", "KEY=value\r", "KEY=\x0bvalue"):
            tokens = list(lexer.tokenize(code))
            assert "".join(t.value for t in tokens) == code


class TestHttpLexer:
    """Edge cases for HTTP lexer."""

    def test_empty_input(self) -> None:
        lexer = get_lexer("http")
        tokens = list(lexer.tokenize(""))
        assert tokens == []

    def test_request_line_only(self) -> None:
        lexer = get_lexer("http")
        code = "GET / HTTP/1.1"
        tokens = list(lexer.tokenize(code))
        assert any(t.type == TokenType.GENERIC_HEADING for t in tokens)
        assert "".join(t.value for t in tokens) == code

    def test_response_status(self) -> None:
        lexer = get_lexer("http")
        code = "HTTP/1.1 200 OK"
        tokens = list(lexer.tokenize(code))
        assert any(t.type == TokenType.GENERIC_HEADING for t in tokens)
        assert "".join(t.value for t in tokens) == code

    def test_header_line(self) -> None:
        lexer = get_lexer("http")
        code = "Content-Type: application/json"
        tokens = list(lexer.tokenize(code))
        assert any(t.type == TokenType.NAME_ATTRIBUTE for t in tokens)
        assert "".join(t.value for t in tokens) == code


class TestMergeLexer:
    """Edge cases for merge conflict lexer."""

    def test_empty_input(self) -> None:
        lexer = get_lexer("merge")
        tokens = list(lexer.tokenize(""))
        assert tokens == []

    def test_markers_only_reconstructs(self) -> None:
        lexer = get_lexer("merge")
        code = "<<<<<<< HEAD\n=======\n>>>>>>> branch"
        tokens = list(lexer.tokenize(code))
        assert "".join(t.value for t in tokens) == code

    def test_deleted_heading_inserted_types(self) -> None:
        lexer = get_lexer("merge")
        code = "<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> branch"
        tokens = list(lexer.tokenize(code))
        types = [t.type for t in tokens]
        assert TokenType.GENERIC_DELETED in types
        assert TokenType.GENERIC_HEADING in types
        assert TokenType.GENERIC_INSERTED in types
        assert "".join(t.value for t in tokens) == code
