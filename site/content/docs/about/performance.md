---
title: "Measuring Rosettes syntax highlighting performance"
description: "Check the benchmark workload and environment before comparing highlighting times with your own code."
draft: false
weight: 30
lang: en
type: doc
tags:
- performance
- benchmarks
keywords:
- performance
- benchmarks
- speed
- optimization
icon: zap
nav_title: "Performance"
---

# Measuring Rosettes syntax highlighting performance

Measure the time to render the code on a typical page. Include short snippets,
large files and the languages you publish. Compare the same output options
and record the Python build, package versions and worker count.

## Benchmarks

For a comparison with Pygments, run the repository benchmark from a checkout
in a fresh virtual environment. The checkout can differ from the PyPI release.

```bash
python -m pip install -e . pytest pygments
python -m benchmarks.benchmark_vs_pygments
```

Divide the Pygments time by the Rosettes time. A ratio above one favors
Rosettes for that input. The batch test compares concurrent Rosettes with
sequential Pygments. For the cost of threading alone, compare a loop with
`highlight_many()` on the same interpreter.

The tables below preserve earlier measurements and illustrative estimates.
They predate the current guide and do not establish release targets.
The original 10,000-line Python example reported these times on an Apple M1 Pro with Python 3.14.

| Operation | Time |
|-----------|------|
| Tokenize | 12ms |
| Highlight | 18ms |
| Parallel (8 blocks) | 22ms |

## Time Complexity

### O(n) guaranteed?

Linear time is the design goal. These estimates illustrate linear scaling. They do not prove a worst-case bound for every lexer.

| Input Size | Time |
|------------|------|
| 1,000 chars | ~0.1ms |
| 10,000 chars | ~1ms |
| 100,000 chars | ~10ms |
| 1,000,000 chars | ~100ms |

The model assumes a fixed cost per character.

### Why State Machines?

Regex-based parsing can exhibit catastrophic backtracking:

```
Pattern: (a+)+$
Input:   "aaaaaaaaaaaaaaaaaaaaaaaaaaaa!"

Regex:   Exponential time (2^n attempts)
Rosettes: Linear time (n character reads)
```

---

## Memory Usage

Earlier size estimates depend on the Python build and exclude some referenced objects.

| Component | Memory |
|-----------|--------|
| Lexer instance | ~1 KB |
| Token | 72 bytes |
| 10,000 tokens | ~720 KB |

Tokens are `NamedTuple`s—lightweight and cache-friendly.

---

## Optimization Tips

### Use `highlight_many()` for Multiple Blocks

Rosettes starts a thread pool at eight blocks. Compare both paths before choosing a worker count.

```python
from rosettes import highlight, highlight_many

blocks = [("print(42)", "python")] * 8
# Sequential
results = [highlight(code, lang) for code, lang in blocks]

# Batch
results = highlight_many(blocks)
```

The four-block row is a historical comparison. The current batch function skips the thread pool at that size.

| Blocks | Sequential | Parallel | Speedup |
|--------|------------|----------|---------|
| 4 | 10ms | 12ms | 0.83x (overhead) |
| 8 | 20ms | 15ms | 1.33x |
| 50 | 125ms | 70ms | 1.79x |
| 100 | 250ms | 130ms | 1.92x |

### Skip Line Features When Not Needed

Line emphasis requires position tracking.

```python
code = "x = 1\nprint(x)"
# Without line features
html = highlight(code, "python")

# With line emphasis
html = highlight(code, "python", hl_lines={2})
```

The earlier guide estimated about 15% overhead. The cost depends on line length and token count.

### Reuse Lexer Instances

Lexers are cached automatically:

```python
from rosettes import get_lexer

# Same instance returned (cached)
lexer1 = get_lexer("python")
lexer2 = get_lexer("python")
assert lexer1 is lexer2  # True
```

No need to manually cache lexers.

---

## Parallel Scaling

### GIL Python (3.13 and earlier)

Historical comparison only. Rosettes 0.2.0 requires Python 3.14 or later. A GIL-enabled interpreter limits CPU-bound Python threads.

| Workers | Speedup |
|---------|---------|
| 1 | 1.0x |
| 2 | 1.1x |
| 4 | 1.15x |
| 8 | 1.2x |

Threads can still overlap I/O while the GIL is enabled.

### Free-Threading (3.14t)

With free-threading enabled, true parallelism is achieved:

| Workers | Speedup |
|---------|---------|
| 1 | 1.0x |
| 2 | 1.8x |
| 4 | 3.2x |
| 8 | 4.5x |

In this example the gain per extra worker falls after four workers.

---

## Profiling

Profile your highlighting with `cProfile`:

```python
import cProfile
from rosettes import highlight

code = open("large_file.py").read()

cProfile.run('highlight(code, "python")', sort="cumtime")
```

Or use `timeit` for quick benchmarks:

```python
import timeit
from rosettes import highlight

code = "def foo(): pass\n" * 10000

time = timeit.timeit(
    lambda: highlight(code, "python"),
    number=100,
)
print(f"Average: {time/100*1000:.2f}ms")
```

---

## Characteristics

Compare complete builds as well as individual calls. A change that speeds up
one lexer may have little effect on a site that spends most of its time reading files.

## Next Steps
- [[docs/highlighting/parallel|Parallel Processing]] — Using `highlight_many()`
