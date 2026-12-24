# Rosettes Product Principles

What "good" means for Rosettes, so contributors and coding agents share the same bar. Grounded in README.md, docs/architecture-guide.md, the module docstring of src/rosettes/__init__.py, and the test suites.

## What Rosettes is

Rosettes "turns source code into HTML with a Python function" (README.md). It is a pure-Python syntax highlighter and Pygments alternative "for secure code highlighting and existing CSS themes" (pyproject.toml), with no runtime dependencies, for Python 3.14+. All lexers are hand-written state machines described as having "O(n) guaranteed performance and zero ReDoS vulnerability" (src/rosettes/__init__.py). Version 0.2.1 lists 60 languages. Output uses semantic classes (.syntax-declaration) by default, or Pygments-compatible classes with css_class_style="pygments". Themes map tokens to semantic roles and generate CSS custom properties. Patitas uses Rosettes for fenced code blocks through patitas[syntax] (README.md); Furatena depends on patitas[syntax] and imports rosettes directly, and Chirp depends on patitas[syntax] and imports rosettes in its devtools (as of 2026-12-24). The package classifier says Beta.

## Core priorities (in order)

1. **Correct token output.** Lexers must classify tokens as the committed fixtures in tests/fixtures expect, and concatenating token values must reproduce the input.
2. **Safe HTML output.** Source text must be escaped in highlighted HTML so code cannot inject markup.
3. **Predictable performance.** State-machine lexers should stay linear on pathological inputs.
4. **Thread safety on free-threaded Python.** Lexers are stateless, formatters immutable, and registry lookups cached (src/rosettes/__init__.py).
5. **Stable public API and output contract.** Names in rosettes.__all__, wrapper elements, and CSS class names are contracts for downstream stylesheets and packages.

## Merge bar

- **BLOCKER:** any deterministic check in .cursor/skills/verify-rosettes/SKILL.md fails; token fixture regressions; escaping regressions; thread-safety failures; public API, CSS class, or downstream (Patitas, Furatena, Chirp) failures caused by the change.
- **FOLLOW-UP:** advisory critique findings and issues already present on origin/main.

## Open product questions

- TODO(lawrence): Confirm whether highlight(..., show_linenos=True) should emit line numbers. On dded9bd it returns the same output as show_linenos=False, while the 0.1.0 release notes list "Line numbers with show_linenos".
- TODO(lawrence): Confirm whether the env lexer should preserve Unicode whitespace (U+00A0, U+2003), CR, VT, FF, and U+2028. On dded9bd it drops them, so tokens no longer reconstruct the input.
- TODO(lawrence): Confirm acceptable time budgets for pathological inputs before they gate merges.
