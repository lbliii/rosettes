---
title: "Use a Pygments stylesheet with Rosettes HTML"
description: "Enable Pygments class names and inspect the emitted spans when a theme leaves some tokens unstyled."
draft: false
weight: 20
lang: en
type: doc
tags:
- pygments
- themes
keywords:
- pygments
- themes
- monokai
- dracula
icon: palette
nav_title: "Pygments Themes"
---

# Use a Pygments stylesheet with Rosettes HTML

Check a familiar snippet against your stylesheet. Rosettes can use Pygments class names, but the lexers can assign different classes to the same word.

If your stylesheet loads and the block still looks plain, [inspect the wrapper around one token](../css-classes/#why-python-markdown-code-blocks-have-no-colors).

## Enable Pygments Classes

```python
from rosettes import highlight

code = 'def greet():\n    return "Hello"'
html = highlight(code, "python", css_class_style="pygments")
```

The wrapper is `.highlight`. The first two words get these spans.

```html
<span class="kd">def</span> <span class="n">greet</span>
```

## Using a Pygments Theme

### Option 1: CDN

If you host CSS on a CDN, link to your Pygments stylesheet in the page head.
Check that the file contains selectors like `.highlight .kd`. A highlight.js
theme uses different class names such as `.hljs-keyword`.

### Option 2: Generate from Pygments

If you have Pygments installed:

```bash
pygmentize -S monokai -f html -a .highlight > monokai.css
```

### Option 3: Copy a Theme

For a small Monokai-style example, add these rules to your page.

```css
.highlight { background: #272822; color: #f8f8f2; }
.highlight .kd { color: #66d9ef; }
.highlight .c { color: #75715e } /* Comment */
.highlight .k { color: #66d9ef } /* Keyword */
.highlight .n { color: #f8f8f2 } /* Name */
.highlight .o { color: #f92672 } /* Operator */
.highlight .p { color: #f8f8f2 } /* Punctuation */
.highlight .s { color: #e6db74 } /* String */
.highlight .m { color: #ae81ff } /* Number */
.highlight .nf { color: #a6e22e } /* Name.Function */
.highlight .nc { color: #a6e22e } /* Name.Class */
.highlight .nd { color: #a6e22e } /* Name.Decorator */
.highlight .nb { color: #f8f8f2 } /* Name.Builtin */
```

---

## Popular Themes

| Theme | Style | Background |
|-------|-------|------------|
| Monokai | Dark | `#272822` |
| Dracula | Dark | `#282a36` |
| One Dark | Dark | `#282c34` |
| Solarized Dark | Dark | `#002b36` |
| Solarized Light | Light | `#fdf6e3` |
| GitHub | Light | `#ffffff` |
| GitHub Dark | Dark | `#0d1117` |

---

## Container Class

When using Pygments style, the container class changes:

```python
# Semantic style (default)
html = highlight(code, "python")
# <div class="rosettes">

# Pygments style
html = highlight(code, "python", css_class_style="pygments")
# <div class="highlight">

# Custom container
html = highlight(code, "python", css_class_style="pygments", css_class="codehilite")
# <div class="codehilite">
```

---

## Migration from Pygments

If you're switching from Pygments to Rosettes:

1. Keep your existing CSS theme
2. Use `css_class_style="pygments"`
3. Check declarations, strings and comments in each theme. Add rules for any unmatched classes.

```python
# Before (Pygments)
from pygments import highlight as pyg_highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter

code = 'def greet():\n    return "Hello"'
html = pyg_highlight(code, PythonLexer(), HtmlFormatter())

# After (Rosettes)
from rosettes import highlight

html = highlight(code, "python", css_class_style="pygments")
```

---

## Next Steps

- [[docs/styling/custom-themes|Custom Themes]] — Build your own theme
- [[docs/tutorials/migrate-from-pygments|Migration Guide]] — Full migration walkthrough
