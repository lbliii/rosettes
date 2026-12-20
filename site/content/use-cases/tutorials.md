---
title: Point to the line that changed.
description: Give a tutorial reader just enough context to find the change in a larger
  function.
layout: page
type: doc
weight: 11
---

## Keep the whole function

Show the greeting and emphasize the assignment that a reader needs to edit.

```python
from rosettes import highlight

source = '''def greet(name):
    message = f"Hello, {name}!"
    return message'''
html = highlight(source, "python", hl_lines={2})
print(html)
```

## Verify the line

Add this rule to a light page so the changed line stands out.

```css
.rosettes .hll { background: #ffe6a3; }
```

Line numbers start at one. Inspect the markup for `hll` on the second line. Pair the visual emphasis with the instruction “Change the greeting in the assignment to `message`” so the step still works without color.

[Highlight specific lines](/docs/highlighting/line-highlighting/)
