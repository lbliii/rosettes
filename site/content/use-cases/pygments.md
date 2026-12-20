---
title: Keep the theme your readers know.
description: Compare the wrapper and token classes on one page before converting the
  rest of a documentation site.
layout: page
type: doc
weight: 10
---

## Start with a familiar block

Pick a page with declarations, strings and comments. Keep your existing CSS loaded and select the Pygments class style.

```python
from rosettes import highlight

sample = 'def greet():\n    return "Hello"  # change this string'
html = highlight(sample, "python", css_class_style="pygments")
print(html)
```

## Compare the selectors

Look for the `highlight` wrapper and the `kd` token on `def`. Inspect the matching CSS rule in your browser. Compare a string and a comment as well, since two lexers can classify the same text differently.

If the wrapper matches but a color differs, inspect the [token types](/docs/reference/token-types/) before changing your global CSS.

[Read the migration guide](/docs/tutorials/migrate-from-pygments/)
