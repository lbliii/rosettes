---
name: verify-rosettes-author
description: Verify Rosettes from the author and theme persona - language tokens, HTML classes, aliases, Pygments class style, line highlighting, terminal output, committed token fixtures, and palette CSS.
---

# Verify Rosettes - Author and Theme Persona

An author or theme owner writes code samples and stylesheets and expects correct tokens, stable CSS classes, working line highlighting, and palette CSS that matches the classes.

## Deterministic check (pass/fail gate)

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py author --run-id <run-id>
~~~

Checks: rosettes imports from this checkout with the GIL off; a python snippet highlights with semantic classes and escaped text; the alias py matches python; javascript highlights; css_class_style="pygments" uses the .highlight wrapper; hl_lines marks the line with .hll; the terminal formatter emits ANSI escapes; all listed languages tokenize and highlight a small snippet and reconstruct it; all committed token fixtures match the lexers; every built-in palette generates --syntax-* CSS; a highlighted page written to a temporary file keeps token classes; the temporary directory is cleaned up; author-facing suites pass (lexers and fixtures, formatters, themes, edge cases).

Evidence: .verify-artifacts/author/<run-id>/.

## Advisory critique rubric (report only, not a gate)

- **Token quality:** are keywords, names, and literals classified as readers expect for each language?
- **Class stability:** do wrapper elements and class names stay stable for existing stylesheets?
- **Theme coverage:** do palettes style every emitted class, in light and dark modes?
- **Documented options:** do options such as show_linenos do what the docs say?

See [../features/author.md](../features/author.md).
