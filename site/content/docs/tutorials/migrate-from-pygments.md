---
title: "Replace Pygments highlighting calls with Rosettes"
description: "Translate a Python HTML highlighting call and compare the resulting markup before changing your renderer."
draft: false
weight: 10
lang: en
type: doc
tags:
- migration
- pygments
keywords:
- migration
- pygments
- switch
icon: arrow-right
nav_title: "Migrate from Pygments"
---

# Replace Pygments highlighting calls with Rosettes

Try one page before switching your whole site. Keep a copy of the original so you can compare colors and line formatting.

## Compare the copied code

A reader copying `a < b` needs the literal less-than sign. Compare the text
first, then the colors. Run this with Pygments and Rosettes installed.

```python
from html.parser import HTMLParser
from pygments import highlight as pygments_html
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer
from rosettes import highlight

class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

source = 'print("a < b")'
before = pygments_html(source, PythonLexer(), HtmlFormatter())
after = highlight(source, "python", css_class_style="pygments")
for fragment in (before, after):
    parser = Text()
    parser.feed(fragment)
    assert "".join(parser.parts).rstrip("\n") == source
    assert 'class="highlight"' in fragment
```

This allows a final newline. Both blocks preserve the sample and use the
[default Pygments wrapper](https://pygments.org/docs/formatters/#HtmlFormatter),
but individual tokens can still get different classes. If the sample looks
plain, [match the stylesheet to the actual spans](https://lbliii.github.io/rosettes/docs/styling/css-classes/#why-python-markdown-code-blocks-have-no-colors).
If other parts of the published page changed too, [trace the docs build](https://lbliii.github.io/lbliii/python-docs-troubleshooting/).

## Prerequisites

- Python 3.14+
- Existing Pygments-based highlighting
- HTML output (Rosettes doesn't support LaTeX, RTF, etc.)

## Step 1: Install Rosettes

```bash
python -m pip install rosettes
```

## Step 2: Update Imports

**Before (Pygments):**

```python
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.util import ClassNotFound
from pygments.formatters import HtmlFormatter
```

**After (Rosettes):**

```python
from rosettes import highlight, supports_language
```

## Step 3: Update Highlighting Calls

**Before (Pygments):**

```python
def highlight_code(code: str, language: str) -> str:
    try:
        lexer = get_lexer_by_name(language)
    except ClassNotFound:
        lexer = TextLexer()
    
    formatter = HtmlFormatter(cssclass="highlight")
    return highlight(code, lexer, formatter)
```

**After (Rosettes):**

```python
def highlight_code(code: str, language: str) -> str:
    if not supports_language(language):
        language = "plaintext"
    
    return highlight(code, language, css_class_style="pygments")
```

The fallback keeps the text of unknown code fences and escapes it for HTML.

## Step 4: Keep Your CSS

Load your existing stylesheet. Check that it has rules for the classes Rosettes emits.

```css
/* Your existing Pygments theme */
.highlight { background: #272822; color: #f8f8f2; }
.highlight .kd { color: #66d9ef; }
.highlight .k { color: #66d9ef; }
.highlight .nf { color: #a6e22e; }
/* ... */
```

For Python, look for `.kd` on `def` and `.n` on the name that follows. A rule for `.nf` won’t reach that name.

## Step 5: Update Line Highlighting (Optional)

**Before (Pygments):**

```python
formatter = HtmlFormatter(
    linenos=True,
    hl_lines=[2, 3, 4],
)
```

**After (Rosettes):**

```python
html = highlight(
    code,
    language,
    hl_lines={2, 3, 4},  # Note: set, not list
    css_class_style="pygments",
)
```

Rosettes wraps selected lines in `.hll`. Pass `show_linenos=True` for `<span class="lineno">` numbers, or [see the line-number markup](../../highlighting/line-highlighting/#line-numbers).

## Step 6: Update Parallel Highlighting (Optional)

**Before (Pygments):**

```python
from concurrent.futures import ThreadPoolExecutor

def highlight_many_pygments(blocks):
    with ThreadPoolExecutor(max_workers=4) as executor:
        return list(executor.map(
            lambda b: highlight_code(b[0], b[1]),
            blocks
        ))
```

**After (Rosettes):**

```python
from rosettes import highlight_many

def highlight_many_rosettes(blocks):
    return highlight_many(blocks, css_class_style="pygments")
```

Results follow the input order. For unknown languages, apply the same fallback as above.

## Complete Migration Example

**Before:**

```python
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.util import ClassNotFound
from pygments.formatters import HtmlFormatter

class CodeHighlighter:
    def __init__(self):
        self.formatter = HtmlFormatter(cssclass="highlight")
    
    def highlight(self, code: str, language: str) -> str:
        try:
            lexer = get_lexer_by_name(language)
        except ClassNotFound:
            lexer = TextLexer()
        return highlight(code, lexer, self.formatter)
    
    def highlight_with_lines(
        self,
        code: str,
        language: str,
        hl_lines: list[int],
    ) -> str:
        try:
            lexer = get_lexer_by_name(language)
        except ClassNotFound:
            lexer = TextLexer()
        formatter = HtmlFormatter(
            cssclass="highlight",
            linenos=True,
            hl_lines=hl_lines,
        )
        return highlight(code, lexer, formatter)
```

**After:**

```python
from rosettes import highlight, highlight_many, supports_language

class CodeHighlighter:
    def highlight(self, code: str, language: str) -> str:
        if not supports_language(language):
            language = "plaintext"
        return highlight(code, language, css_class_style="pygments")
    
    def highlight_with_lines(
        self,
        code: str,
        language: str,
        hl_lines: set[int],
    ) -> str:
        if not supports_language(language):
            language = "plaintext"
        return highlight(
            code,
            language,
            hl_lines=hl_lines,
            css_class_style="pygments",
        )
    
    def highlight_batch(
        self,
        blocks: list[tuple[str, str]],
    ) -> list[str]:
        # Validate languages
        validated = [
            (code, lang if supports_language(lang) else "plaintext")
            for code, lang in blocks
        ]
        return highlight_many(validated, css_class_style="pygments")
```

## API Mapping

| Pygments | Rosettes |
|----------|----------|
| `get_lexer_by_name(lang)` | `get_lexer(lang)` |
| `ClassNotFound` exception | `LookupError` exception |
| Check for `ClassNotFound` | `supports_language(lang)` |
| `HtmlFormatter(cssclass=...)` | `highlight(..., css_class=...)` |
| `HtmlFormatter(linenos=True)` | `highlight(..., show_linenos=True)` |
| `hl_lines=[1,2,3]` | `hl_lines={1,2,3}` (set) |

## Known Differences

| Aspect | Pygments | Rosettes |
|--------|----------|----------|
| Languages | Broader coverage and plugins | [Check your languages](../../reference/languages/) |
| Output formats | HTML, LaTeX, RTF, etc. | HTML, terminal, plain text |
| `hl_lines` type | `list` | `set` or `frozenset` |
| Line number format | Configurable | Supplied by your page |

## Verification

Run these checks before switching the rest of the site.

1. Compare the original and new pages in light and dark themes.
2. Inspect the selectors on declarations, strings and comments.
3. Time the same pages before and after.
4. Test every language label, including an unknown one.

```python
# Quick verification
from rosettes import highlight

html = highlight("def foo(): pass", "python", css_class_style="pygments")
assert '<span class="kd">def</span>' in html
assert '<span class="n">foo</span>' in html
print("Both selectors match")
```

## Next Steps

- [[docs/highlighting/parallel|Parallel Processing]] — Optimize batch highlighting
- [[docs/about/comparison|Comparison]] — Full Rosettes vs Pygments comparison
- [[docs/styling/pygments-themes|Pygments Themes]] — Theme compatibility details
