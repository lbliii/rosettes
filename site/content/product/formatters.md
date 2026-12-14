---
title: Take one snippet to two screens.
description: Send the same source to a web page and a terminal without maintaining
  separate examples.
layout: page
type: doc
weight: 11
---

## Choose the destination

Keep the original string around. A formatter needs the source code, so feed it the same input for each destination.

```python
from rosettes import highlight

source = "print('Ready')"
page = highlight(source, "python")
console = highlight(source, "python", formatter="terminal")
print(console)
```

## Check the boundary

Inspect `page` in a browser with a matching stylesheet. Check `console` in a terminal that supports ANSI colors. If you save the output to a file, decide whether the reader needs color codes or plain source.

[Choose a formatter →](/docs/formatters/)
