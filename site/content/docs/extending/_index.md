---
title: "Extend Rosettes with custom output formats"
description: "Choose a formatter or palette when the built-in HTML and terminal output do not match your application."
draft: false
weight: 48
lang: en
type: doc
cascade:
  type: doc
tags:
- extending
- customization
keywords:
- extending
- custom
- formatter
- palette
icon: starburst
nav_title: "Extending"
---

# Extend Rosettes with custom output formats

Use [CSS](../styling/) to change colors on a single page. For a shared palette, a new output format or code analysis, work with the Python API.

## Overview

Rosettes provides three extension points:

| Extension Point | Use Case |
|-----------------|----------|
| Custom Formatter | Terminal output, LaTeX, JSON, custom HTML |
| Custom Palette | Brand colors, new themes, CSS variable generation |
| Raw Tokens | Code analysis, transformations, metrics |

## In This Section

:::{child-cards}
:columns: 1
:include: pages
:fields: title, description, icon
:::
