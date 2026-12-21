---
title: "When to use Rosettes for syntax highlighting"
description: "Explore the lexer design, compare output options and check the performance evidence for your workload."
draft: false
weight: 60
lang: en
type: doc
cascade:
  type: doc
tags:
- about
- architecture
keywords:
- about
- architecture
- philosophy
- python syntax highlighter
- pygments alternative
icon: info
nav_title: "About"
---

# When to use Rosettes for syntax highlighting

Use Rosettes when you want the same source code highlighted on a web page
and in a terminal. Save the tokens in a list, then give each formatter
its own iterator over that list.

## Core Principles

A lexer reads the source and labels each piece of text. A formatter turns
those tokens into HTML, ANSI text or plain text. You can use the same lexer
for a page and a command-line preview.

## Why Rosettes?

The package runs on Python 3.14+ without runtime dependencies. Check your
[languages](../reference/languages/) and [output formats](../formatters/)
first. If build time matters, [measure a representative page](./performance/).

Rosettes started as the syntax highlighter for the Bengal static site generator.
Its name comes from the markings on a Bengal cat.

## In This Section

:::{child-cards}
:columns: 2
:include: pages
:fields: title, description, icon
:::
