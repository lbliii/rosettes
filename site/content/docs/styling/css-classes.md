---
title: Syntax highlighting CSS classes for Rosettes and Pygments
nav_title: CSS Classes
description: Diagnose Python Markdown code fences without colors. Match CodeHilite, Pygments and Rosettes wrappers to the right CSS selectors and inspect the rendered HTML.
draft: false
weight: 10
lang: en
type: doc
tags:
- css
- classes
keywords:
- css classes
- semantic
- syntax highlighting
icon: tag
---

<span id="css-classes"></span>

Choose semantic classes for a new stylesheet, Pygments classes for an existing one or hybrid mode for token-level rules.

## Why Python Markdown code blocks have no colors

You add a Python fence to a Markdown page. The indentation looks right, but every word is the same color. Before changing highlighters, inspect one word in the browser. The HTML around `print` tells you which step to check.

| What you see in the rendered page | What to check next |
|---|---|
| Literal backticks | Enable [fenced code](https://python-markdown.github.io/extensions/fenced_code_blocks/) and put the fence at the document root. |
| A `code` element with plain text inside | Specify `python` after the opening fence. Check that Pygments and [CodeHilite](https://python-markdown.github.io/extensions/code_hilite/) are enabled. |
| `<span class="nb">print</span>` with no color | The lexer recognized the word. Check the stylesheet and its wrapper selector. |

[Switch class styles on one sample](https://lbliii.github.io/lbliii/syntax-highlighting-playground/) and inspect the generated CSS. Once the colors match, [compare the time to highlight one Python function](https://lbliii.github.io/lbliii/pygments-rosettes-highlighting/). That measurement covers generating HTML before the browser applies a stylesheet.

### Reproduce the missing color with one line

Install `Markdown` and `Pygments` in the same Python environment. Run this example in a scratch directory. It writes a small preview you can open in a browser.

```python
from pathlib import Path
from markdown import markdown

source = "```python\nprint(\"hello\")\n```"
block = markdown(source, extensions=["fenced_code", "codehilite"])
print(block)

style = ".highlight .nb { color: #6b21a8; }"
Path("preview.html").write_text(
    f"<!doctype html><style>{style}</style>{block}", encoding="utf-8"
)
```

Open `preview.html`. The rule asks for a word inside `.highlight`. CodeHilite wraps this block in `.codehilite`, so the rule never reaches `print`.

```text
div.codehilite
└── pre
    └── code
        └── span.nb    print
```

Replace `.highlight` in the Python string with `.codehilite` and run it again. Refresh the preview. Only `print` turns purple. Now you know the selector reaches the right token.

For a complete theme, generate the stylesheet with that same wrapper and link `syntax.css` from the page.

```bash
pygmentize -S default -f html -a .codehilite > syntax.css
```

If your site already loads CSS for `.highlight`, you can instead pass `extension_configs={"codehilite": {"css_class": "highlight"}}` to `markdown()`. Check the browser’s Styles panel for a missing stylesheet or an overriding rule if a matching selector still has no effect.

### Match the same word in Rosettes

Run `highlight('print("hello")', "python")` with `highlight` imported from `rosettes`. The default HTML gives `print` a semantic class. Keep that class when writing new CSS, or [use Pygments classes](../pygments-themes/) to keep your current theme.

| Renderer for this Python line | Wrapper | Selector for `print` |
|---|---|---|
| Python Markdown with CodeHilite | `codehilite` | `.codehilite .nb` |
| Rosettes defaults | `rosettes` | `.rosettes .syntax-function` |
| Rosettes with `css_class_style="pygments"` | `highlight` | `.highlight .nb` |

The names depend on the language and token. If you want to mark an entire line, [style the highlighted line](../../highlighting/line-highlighting/) instead.

### Can I keep my Pygments stylesheet?

Your existing theme colors Python declarations with `.highlight .kd`.
Changing the highlighter leaves the word `def` on the screen, but the
rule stops matching. Before rewriting the theme, try the same line with
two output settings.

```python
from rosettes import highlight

source = "def total(price, tax):\n    return price + tax"
print(highlight(source, "python", css_class_style="semantic"))
print(highlight(source, "python", css_class_style="pygments"))
```

| Rosettes setting | Selector for this `def` | Does the old rule match? |
|---|---|---|
| `semantic` | `.rosettes .syntax-declaration` | No |
| `pygments` | `.highlight .kd` | Yes |

[Keep the CSS still and switch the markup](https://lbliii.github.io/lbliii/syntax-highlighting-playground/#compare).
The download writes two Python fragments. Inspect the outer element
and the span around `def` in each one.

If you maintain a Pygments theme, the second setting lets you reuse
this rule while migrating one page at a time. If you own a new theme,
the first gives you readable names. Check the rest of your languages
before switching the whole site. Token choices can differ between lexers.

## Semantic Classes

Semantic mode uses role-based class names. Each token maps to a `SyntaxRole`, which determines the CSS class. Themes define colors for roles, not individual token types.

### Control & Structure

| Class | Role | Example Tokens |
|-------|------|----------------|
| `.syntax-control` | CONTROL_FLOW | `if`, `for`, `while`, `return`, `and`, `or` |
| `.syntax-declaration` | DECLARATION | `def`, `class`, `let`, `const`, `var` |
| `.syntax-import` | IMPORT | `import`, `from`, `as`, `#include` |

### Data & Literals

| Class | Role | Example Tokens |
|-------|------|----------------|
| `.syntax-string` | STRING | `"hello"`, `'world'`, `` `backtick` `` |
| `.syntax-docstring` | DOCSTRING | `"""docstring"""`, `/** comment */` |
| `.syntax-number` | NUMBER | `42`, `3.14`, `0xff`, `0b1010` |
| `.syntax-boolean` | BOOLEAN | `True`, `False`, `None` |

### Identifiers

| Class | Role | Example Tokens |
|-------|------|----------------|
| `.syntax-type` | TYPE | `MyClass`, `int`, `str`, `ValueError` |
| `.syntax-function` | FUNCTION | `print`, `len`, `range` |
| `.syntax-variable` | VARIABLE | `my_var`, `x`, `count` |
| `.syntax-constant` | CONSTANT | `PI`, `MAX_SIZE`, `self`, `__name__` |
| `.syntax-attribute` | ATTRIBUTE | `@property`, `.name`, `.value` |
| `.syntax-namespace` | NAMESPACE | `package.module`, `std.io` |
| `.syntax-tag` | TAG | HTML/XML tag names |

### Documentation

| Class | Role | Example Tokens |
|-------|------|----------------|
| `.syntax-comment` | COMMENT | `# comment`, `// comment`, `/* ... */` |
| `.syntax-docstring` | DOCSTRING | `"""docstring"""` |

### Operators & Punctuation

| Class | Role | Example Tokens |
|-------|------|----------------|
| `.syntax-operator` | OPERATOR | `+`, `-`, `=`, `*`, `/` |
| `.syntax-punctuation` | PUNCTUATION | `(`, `)`, `,`, `;`, `:` |

### Special

| Class | Role | Example Tokens |
|-------|------|----------------|
| `.syntax-string` | STRING (escape) | `\n`, `\t` in strings |
| `.syntax-regex` | REGEX | `/pattern/` in JavaScript |
| `.syntax-error` | ERROR | Invalid syntax tokens |
| `.syntax-warning` | WARNING | Diagnostic markers |
| `.syntax-added` | ADDED | `+added` in diffs |
| `.syntax-removed` | REMOVED | `-removed` in diffs |
| `.syntax-muted` | MUTED | Less prominent elements |

Note: Plain text and whitespace receive no span (no class). They use the default text color.

---

## Pygments Classes

To try a Pygments theme, use `css_class_style="pygments"`. Token types map directly to Pygments CSS class suffixes.

### Keywords

| Pygments | Semantic Role | Description |
|----------|---------------|-------------|
| `.k` | `.syntax-control` | Keyword |
| `.kc` | `.syntax-boolean` | Keyword.Constant |
| `.kd` | `.syntax-declaration` | Keyword.Declaration |
| `.kn` | `.syntax-import` | Keyword.Namespace |
| `.kt` | `.syntax-type` | Keyword.Type |

### Names

| Pygments | Semantic Role | Description |
|----------|---------------|-------------|
| `.n` | `.syntax-variable` | Name |
| `.nf` | `.syntax-function` | Name.Function |
| `.nc` | `.syntax-type` | Name.Class |
| `.nd` | `.syntax-attribute` | Name.Decorator |
| `.nb` | `.syntax-function` | Name.Builtin |
| `.nv` | `.syntax-variable` | Name.Variable |
| `.na` | `.syntax-attribute` | Name.Attribute |

### Literals

| Pygments | Semantic Role | Description |
|----------|---------------|-------------|
| `.s` | `.syntax-string` | String |
| `.se` | `.syntax-escape` | String.Escape |
| `.si` | `.syntax-escape` | String.Interpol |
| `.m` | `.syntax-number` | Number |
| `.mf` | `.syntax-number` | Number.Float |
| `.mh` | `.syntax-number` | Number.Hex |

### Comments

| Pygments | Semantic Role | Description |
|----------|---------------|-------------|
| `.c` | `.syntax-comment` | Comment |
| `.c1` | `.syntax-comment` | Comment.Single |
| `.cm` | `.syntax-comment` | Comment.Multiline |
| `.sd` | `.syntax-docstring` | String.Doc |

### Operators & Punctuation

| Pygments | Semantic Role | Description |
|----------|---------------|-------------|
| `.o` | `.syntax-operator` | Operator |
| `.p` | `.syntax-punctuation` | Punctuation |

---

## Hybrid Mode

Use `css_class_style="semantic-hybrid"` to emit both role and token-type classes. This lets themes distinguish e.g. builtins from user-defined functions:

```python
>>> from rosettes import highlight
>>> html = highlight("print(x)", "python", css_class_style="semantic-hybrid")
>>> "syntax-function" in html and "syntax-name-builtin" in html
True
```

Output: `class="syntax-function syntax-name-builtin"` for `print`, `class="syntax-variable syntax-name"` for `x`.

Override in CSS:

```css
.syntax-function { color: var(--syntax-function); }
.syntax-name-builtin { color: var(--syntax-builtin); }
```

---

## Container Classes

The HTML output is wrapped in a container:

```html
<div class="rosettes" data-language="python">
  <pre><code>...</code></pre>
</div>
```

| Class | Description |
|-------|-------------|
| `.rosettes` | Container (semantic and hybrid styles) |
| `.highlight` | Container (pygments style) |
| `.hll` | Highlighted line |
| `.lineno` | Line number from `show_linenos=True` |

---

## Next Steps

- [[docs/styling/pygments-themes|Pygments Themes]] — Use existing Pygments themes
- [[docs/styling/custom-themes|Custom Themes]] — Build your own theme
