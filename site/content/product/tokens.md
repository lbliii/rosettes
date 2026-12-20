---
title: See what your stylesheet receives.
description: Inspect the HTML for a single Python declaration before you choose a
  theme.
layout: page
type: doc
weight: 10
---

## Find the selector

Print the HTML for the greeting on the homepage. Find `def` and `return` in the output.

```python
from rosettes import highlight

source = 'def greet():\n    return "Hello"'
html = highlight(source, "python")
print(html)
```

Look for `<span class="syntax-declaration">def</span>`. The word `return` has the class `syntax-control`, so the rule below changes only `def` in this example.

## Give declarations their own color

```css
.rosettes .syntax-declaration {
  color: #873249;
  font-weight: 600;
}
```

Add the rule to the [quickstart page](/docs/get-started/quickstart/) after its other rules. Check the contrast in both themes before applying the same rule to every code block.

[Explore CSS classes](/docs/styling/css-classes/)
