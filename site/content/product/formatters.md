---
title: Take one snippet to two screens.
description: Send the same source to a web page and a terminal without maintaining
  separate examples.
layout: page
type: doc
weight: 11
---

## Choose the destination

Use the original source for both calls. Passing the HTML to the terminal formatter would highlight the tags too.

```python
from rosettes import highlight

source = 'def greet():\n    return "Hello"'
page = highlight(source, "python")
console = highlight(source, "python", formatter="terminal")
print(console)
```

## Check the boundary

Insert `page` in the body of the [quickstart page](/docs/get-started/quickstart/). Print `console` in an ANSI terminal. For a downloadable Python file, save `source`.

[Choose a formatter](/docs/formatters/)
