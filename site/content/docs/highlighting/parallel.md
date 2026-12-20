---
title: Parallel Processing
description: Highlight multiple code blocks concurrently with highlight_many()
draft: false
weight: 20
lang: en
type: doc
tags:
- parallel
- performance
keywords:
- highlight_many
- parallel
- concurrent
- free-threading
icon: cpu
---

# Parallel Processing

Collect the code fences in reading order. Each result has the same position
as its source, so you can put it back in the right page.

## When to Use

Use `highlight()` for a single snippet. Use `highlight_many()` when you have
a collection. Rosettes 0.2.0 runs fewer than eight blocks sequentially.
At eight or more it creates a thread pool. Small snippets can take longer
when thread setup costs more than the work.

## `highlight_many()`

Mix ordinary pairs with `HighlightItem` when one block needs line emphasis.

```python
from rosettes import HighlightItem, highlight_many

blocks = [
    HighlightItem("x = 1\nprint(x)", "python", hl_lines=frozenset({2})),
    ("const x = 1;", "javascript"),
    ("fn main() {}", "rust"),
    ('{"key": "value"}', "json"),
]

results = highlight_many(blocks)
# Returns list of HTML strings in same order as input
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `items` | `Iterable` | required | (code, language) pairs or `HighlightItem` |
| `max_workers` | `int` | `min(4, cpu_count)` | Thread count |
| `css_class_style` | `str` | `"semantic"` | `"semantic"`, `"semantic-hybrid"` or `"pygments"` |

### Worker Count

The default caps the pool at four workers. Try other limits on your workload.

```python
# Default worker limit
results = highlight_many(blocks)

# Custom worker count
results = highlight_many(blocks, max_workers=8)
```

:::{note}
More workers doesn't always mean faster. Thread overhead and memory contention can reduce performance beyond 4-8 workers.
:::

---

## `tokenize_many()`

Parallel tokenization for raw token access.

```python
from rosettes import tokenize_many

blocks = [
    ("x = 1", "python"),
    ("let y = 2;", "javascript"),
]

results = tokenize_many(blocks)
# Returns list of token lists

for i, tokens in enumerate(results):
    print(f"Block {i}: {len(tokens)} tokens")
```

---

## Free-Threading Performance

With the GIL disabled, separate blocks can run in parallel. These historical timings compare interpreter modes. They do not predict the gain on a new site.

| Blocks | GIL Python | Free-Threading | Speedup |
|--------|------------|----------------|---------|
| 10 | 15ms | 12ms | 1.25x |
| 50 | 75ms | 42ms | 1.78x |
| 100 | 150ms | 78ms | 1.92x |

### Why It Works

Tokens are immutable and each lexer call keeps its own position. If you pass
a custom formatter, make sure concurrent calls can safely share it.

## Example: Static Site Generator

```python
from rosettes import highlight_many

def highlight_all_code_blocks(pages: list[dict]) -> list[dict]:
    """Highlight all code blocks across all pages."""
    
    # Collect all code blocks
    blocks = []
    block_locations = []  # Track which page/block each belongs to
    
    for page_idx, page in enumerate(pages):
        for block_idx, block in enumerate(page["code_blocks"]):
            blocks.append((block["code"], block["language"]))
            block_locations.append((page_idx, block_idx))
    
    # Highlight in parallel
    results = highlight_many(blocks)
    
    # Assign results back to pages
    for (page_idx, block_idx), html in zip(block_locations, results):
        pages[page_idx]["code_blocks"][block_idx]["html"] = html
    
    return pages
```

---

## Next Steps

- [[docs/about/thread-safety|Thread Safety]] — How Rosettes achieves thread safety
- [[docs/about/performance|Performance]] — Benchmarks and optimization tips
