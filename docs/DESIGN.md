# Rosettes Design Principles

Rosettes is a library, so "design" means the tokens it produces, the HTML and CSS classes it emits, the themes it generates, and the Python API integrators use. Grounded in README.md, docs/architecture-guide.md, and src/rosettes/__init__.py.

## Lexing

- Lexers are hand-written state machines (src/rosettes/lexers/*_sm.py) with guaranteed forward progress. Do not add regex backtracking to lexer hot paths.
- Token fixtures in tests/fixtures/<language>/*.tokens.json are the reviewed record of token output. Regenerating them to make tests pass hides lexer regressions (tests.yml fixtures job).
- docs/architecture-guide.md: if token text changes, inspect the lexer first; if only colors change, compare emitted selectors with the stylesheet.

## Output

- Default HTML: <div class="rosettes" data-language="python"><pre><code> with <span class="syntax-..."> tokens. css_class_style="pygments" uses <div class="highlight"> and Pygments classes such as .kd.
- hl_lines wraps the marked line in <span class="hll">.
- show_linenos prefixes each source line with <span class="lineno">.
- Source text is escaped (&lt;, &gt;, &amp;, &quot;, &#x27;) by src/rosettes/_escape.py.
- HTML attribute values from formatter options (`css_class`, `data_language`, `class_prefix`, `lineno_class`, `hl_line_class`) are escaped the same way.
- The terminal formatter emits ANSI escapes.

## Themes

- Tokens map to about 20 semantic roles; palettes define colors per role.
- SyntaxPalette.to_css_vars() emits --syntax-* custom properties. The adaptive "github" palette uses generate_css() with prefers-color-scheme media queries.

## API design

- highlight(), tokenize(), highlight_many(), and tokenize_many() are the high-level API. get_lexer(), list_languages(), and supports_language() expose the registry; unknown languages raise LookupError.
- content_hash() gives deterministic cache keys for (code, language, hl_lines, show_linenos).
- Submodules are internal; top-level exports in rosettes.__all__ are the supported API.

## Verification requirement

Run the persona checks in .cursor/skills/verify-rosettes/SKILL.md for changes to lexers, formatters, escaping, themes, the registry, parallelism, or the public API.

## Open design questions

- TODO(lawrence): Confirm which CSS class names and wrapper elements downstream stylesheets depend on and must stay stable.
- tests/formatters/test_html_formatter.py::test_show_linenos asserts that show_linenos=True emits `<span class="lineno">` and that False omits it.
