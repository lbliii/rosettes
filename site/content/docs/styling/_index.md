---
title: "Style syntax-highlighted code from Rosettes"
description: "Choose semantic classes or Pygments-compatible output and troubleshoot selectors that leave code unstyled."
draft: false
weight: 30
lang: en
type: doc
cascade:
  type: doc
tags:
- styling
- css
- themes
keywords:
- css
- themes
- styling
- colors
- pygments themes
- syntax highlighting css
icon: palette
nav_title: "Styling"
---

# Style syntax-highlighted code from Rosettes

Rosettes adds classes to the HTML. The browser needs rules for those classes.
If the code looks like plain text, inspect a word such as `def` and match the
class on the span to a rule in your stylesheet.

## Two Class Styles

| For this stylesheet | Pass to `highlight()` | Selector for Python’s `def` |
| --- | --- | --- |
| New CSS | Use the default | `.rosettes .syntax-declaration` |
| [Pygments theme](./pygments-themes/) | `css_class_style="pygments"` | `.highlight .kd` |

For finer control, [hybrid mode](./css-classes/#hybrid-mode) adds a token class
alongside the role. You can give built-ins like `print` a separate color.

## Quick Start

Add these rules to your stylesheet for a dark version of the
[quickstart](../get-started/quickstart/) greeting. Replace the original rules
so the light background on `pre` doesn’t cover the dark one.

```css
.rosettes pre {
  background: #282a36;
  color: #f8f8f2;
  padding: 1em;
  overflow: auto;
}
.rosettes .syntax-declaration, .rosettes .syntax-control { color: #ff79c6; }
.rosettes .syntax-variable { color: #8be9fd; }
.rosettes .syntax-string { color: #f1fa8c; }
.rosettes .syntax-comment { color: #afbada; }
.rosettes .syntax-number { color: #bd93f9; }
```

## In This Section

[Look up selectors](./css-classes/) · [Reuse Pygments CSS](./pygments-themes/) · [Build a theme](./custom-themes/)
