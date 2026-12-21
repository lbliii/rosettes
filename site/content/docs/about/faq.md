---
title: "Rosettes syntax highlighting questions and answers"
description: "Find answers about supported languages, highlighting behavior and using Rosettes in Python projects."
draft: false
weight: 50
lang: en
type: doc
tags:
- faq
keywords:
- faq
- questions
- help
icon: info
nav_title: "FAQ"
---

# Rosettes syntax highlighting questions and answers

## General

### What is Rosettes?

Rosettes turns source code into HTML, ANSI text or tokens. [Try it on a web page](../../get-started/quickstart/).

### Why "Rosettes"?

Rosettes are the distinctive rose-shaped spots on a Bengal cat's coat. This library was extracted from the [Bengal](https://github.com/lbliii/bengal) static site generator, maintaining the feline naming theme.

### What Python versions are supported?

Python 3.14 and later. Rosettes is designed for modern Python with free-threading support (PEP 703).

---

## Languages

### How many languages are supported?

[60 languages and formats](../../reference/languages/) in 0.2.0, including Python, JavaScript, TypeScript, Rust, Go, C, C++, Java, Ruby, PHP, and more.

### Why not 500+ languages like Pygments?

Each language needs a hand-written lexer. Check the list for your project before switching.

### Can I request a new language?

[Open an issue](https://github.com/lbliii/rosettes/issues) with a short example and the language label you use.

### Does Rosettes support automatic language detection?

No. Rosettes requires explicit language specification. For auto-detection, use filename extensions or a separate library like `pygments.lexers.guess_lexer()`.

---

## Performance

### How much faster is Rosettes than Pygments?

Earlier estimates varied by input size. For a current comparison, [run the benchmark](../performance/) on the same Python build.

| Code Size | Speedup |
|-----------|---------|
| Medium (~50 lines) | 2-4x |
| Large (~500+ lines) | 3-5x |
| Parallel (8+ blocks) | Additional gains on 3.14t |

Compare single-block times separately from batch processing.

### What is ReDoS and why should I care?

ReDoS (Regular Expression Denial of Service) occurs when a regex pattern exhibits exponential backtracking on certain inputs. A crafted string can freeze your application for hours.

Rosettes uses state machines to avoid regex backtracking in the lexer. Large inputs still take time and memory.

### When should I use `highlight_many()`?

Use it for a collection of code blocks. Rosettes processes fewer than eight sequentially and starts a thread pool for larger batches.

---

## Styling

### Can I use my existing Pygments themes?

Try `css_class_style="pygments"` with your existing CSS. [Check the selectors](../../styling/pygments-themes/) on a familiar snippet.

```python
from rosettes import highlight

html = highlight("def greet(): pass", "python", css_class_style="pygments")
```

### What's the difference between semantic and Pygments classes?

For `def`, semantic mode uses `.rosettes .syntax-declaration`.
Pygments mode uses `.highlight .kd`. [Hybrid mode](../../styling/css-classes/#hybrid-mode)
adds token types to the semantic classes.

## Integration

### Does Rosettes work with Sphinx?

Not directly. Sphinx uses Pygments. You'd need to build a Sphinx extension to use Rosettes.

### Does Rosettes work with Jupyter?

Not directly. Jupyter uses Pygments for syntax highlighting. Custom configuration would be needed.

### Does Rosettes work with Bengal?

Yes! Bengal uses Rosettes for all syntax highlighting.

---

## Thread Safety

### Is Rosettes thread-safe?

Yes. All public APIs are thread-safe:

- Tokens are immutable `NamedTuple`s
- Lexers use only local variables
- Registry uses `functools.cache`

### Does Rosettes work with Python 3.14t free-threading?

Yes. Check that the GIL is disabled before measuring [parallel performance](../thread-safety/).

---

## Troubleshooting

### `LookupError: Unknown language`

The language name or alias isn't recognized:

```python
from rosettes import supports_language, list_languages

# Check if language is supported
supports_language("python")  # True
supports_language("cobol")   # False

# List all supported languages
print(list_languages())
```

### Output looks wrong

1. Check you're using the correct language
2. Verify your CSS includes the appropriate classes
3. Check for conflicting CSS rules

### Performance is slower than expected

1. Use `highlight_many()` for multiple blocks
2. Avoid `show_linenos=True` and `hl_lines` unless needed
3. Profile with `cProfile` to identify bottlenecks

---

## Contributing

### How do I add a new language?

1. Create `src/rosettes/lexers/mylang_sm.py` with a state machine lexer
2. Register in `src/rosettes/_registry.py`
3. Add tests in `tests/lexers/test_mylang.py`
4. Submit a pull request

### How do I report a bug?

Open an issue on GitHub with:

- Python version
- Rosettes version
- Minimal reproducing code
- Expected vs actual output
