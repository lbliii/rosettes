---
title: Rosettes | Syntax highlighting in Python
description: Render a snippet and compare its token classes with the selectors in your Pygments stylesheet.
layout: home
---

**Beta · Python 3.14+**

```bash
pip install rosettes
```

```python
from rosettes import highlight

print(highlight("def hello(): pass", "python"))
print(highlight("def hello(): pass", "python", css_class_style="pygments"))
```

Look for the token around `def`. The default formatter emits
`syntax-declaration`. The Pygments option emits `kd`. Compare the emitted classes against your theme on one
page before replacing your current formatter. [Choose a style](/docs/styling/).

## Continue

- [Product overview](/product/)
- [Use cases](/use-cases/)
- [Highlight code](/docs/get-started/)
- [Style the output](/docs/styling/)
- [Browse the documentation](/docs/)
- [How Rosettes works](https://github.com/lbliii/rosettes/blob/main/docs/architecture-guide.md)
