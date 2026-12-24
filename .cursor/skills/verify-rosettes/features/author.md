# Author and theme

A writer or theme owner who highlights code samples and styles the result with CSS.

## Sub-features

- Language lexers and aliases.
- Semantic, semantic-hybrid, and Pygments class styles.
- hl_lines and the terminal formatter.
- Committed token fixtures.
- Palettes and generated CSS.

## How to get to it (user POV)

The author calls highlight(code, language), optionally picks a class style or hl_lines, and adds palette CSS to the page.

## Driving it with persona_checks.py

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py author
~~~

Runs an API driver over snippets, all languages, token fixtures, and palettes, then the author-facing pytest suites.

## Gotchas

- show_linenos=True emits `<span class="lineno">` numbers.
- The adaptive github palette uses generate_css().
