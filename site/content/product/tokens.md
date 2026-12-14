---
title: See what your stylesheet receives.
description: Inspect the HTML for a single Python declaration before you choose a
  theme.
layout: page
type: doc
weight: 10
---

## Find the selector

A highlighter classifies text. A stylesheet decides how those classes look. Start with a small example so that you can see where the two meet.

```python
from rosettes import highlight

html = highlight("def hello(): pass", "python")
print(html)
```

Look for `<span class="syntax-declaration">def</span>`. Your stylesheet can target that token without changing how other words appear.

## Give declarations their own color

```css
.rosettes .syntax-declaration {
  color: #873249;
  font-weight: 600;
}
```

Render the block against your actual page background. Check the contrast in both themes before applying the same rule to every code block.

[Explore CSS classes →](/docs/styling/css-classes/)
