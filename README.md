# ⌾⌾⌾ Rosettes

[![PyPI version](https://img.shields.io/pypi/v/rosettes.svg)](https://pypi.org/project/rosettes/)
[![Build Status](https://github.com/lbliii/rosettes/actions/workflows/tests.yml/badge.svg)](https://github.com/lbliii/rosettes/actions/workflows/tests.yml)
[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://pypi.org/project/rosettes/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

**Keep your code colors when you switch highlighters**

Render a snippet and compare its token classes with the selectors in your Pygments stylesheet.

[Highlight code](https://lbliii.github.io/rosettes/docs/get-started/) · [Style the output](https://lbliii.github.io/rosettes/docs/styling/) · [Architecture](docs/architecture-guide.md)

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
page before replacing your current formatter. [Choose a style](https://lbliii.github.io/rosettes/docs/styling/).

## Usage

<details>
<summary><strong>Basic Highlighting</strong> — Generate HTML from code</summary>

```python
from rosettes import highlight

# Basic highlighting
html = highlight("def foo(): pass", "python")
# <div class="rosettes" data-language="python">...</div>

# With line numbers
html = highlight(code, "python", show_linenos=True)

# Highlight specific lines
html = highlight(code, "python", hl_lines={2, 3, 4})
```

</details>

<details>
<summary><strong>Parallel Processing</strong> — Speed up multiple blocks</summary>

For 8+ code blocks, use `highlight_many()` for parallel processing:

```python
from rosettes import highlight_many

blocks = [
    ("def foo(): pass", "python"),
    ("const x = 1;", "javascript"),
    ("fn main() {}", "rust"),
]

# Highlight in parallel
results = highlight_many(blocks)
```

On Python 3.14t with free-threading, this provides 1.5-2x speedup for 50+ blocks.

</details>

<details>
<summary><strong>Tokenization</strong> — Raw tokens for custom processing</summary>

```python
from rosettes import tokenize

tokens = tokenize("x = 42", "python")
for token in tokens:
    print(f"{token.type.name}: {token.value!r}")
# NAME: 'x'
# WHITESPACE: ' '
# OPERATOR: '='
# WHITESPACE: ' '
# NUMBER_INTEGER: '42'
```

</details>

<details>
<summary><strong>CSS Class Styles</strong> — Semantic or Pygments</summary>

**Semantic (default)** — Readable, self-documenting:

```python
html = highlight(code, "python")
# <span class="syntax-keyword">def</span>
# <span class="syntax-function">hello</span>
```

```css
.syntax-keyword { color: #ff79c6; }
.syntax-function { color: #50fa7b; }
.syntax-string { color: #f1fa8c; }
```

**Pygments-compatible** — Use existing themes:

```python
html = highlight(code, "python", css_class_style="pygments")
# <span class="k">def</span>
# <span class="nf">hello</span>
```

</details>

---

## Supported Languages

<details>
<summary><strong>55 languages</strong> with full syntax support</summary>

| Category | Languages |
|----------|-----------|
| **Core** | Python, JavaScript, TypeScript, JSON, YAML, TOML, Bash, HTML, CSS, Diff |
| **Systems** | C, C++, Rust, Go, Zig |
| **JVM** | Java, Kotlin, Scala, Groovy, Clojure |
| **Apple** | Swift |
| **Scripting** | Ruby, Perl, PHP, Lua, R, PowerShell |
| **Functional** | Haskell, Elixir |
| **Data/Query** | SQL, CSV, GraphQL |
| **Markup** | Markdown, XML |
| **Config** | INI, Nginx, Dockerfile, Makefile, HCL |
| **Schema** | Protobuf |
| **Modern** | Dart, Julia, Nim, Gleam, V |
| **AI/ML** | Mojo, Triton, CUDA, Stan |
| **Other** | PKL, CUE, Tree, Kida, Jinja, Plaintext |

</details>

---

## Architecture

<details>
<summary><strong>State Machine Lexers</strong> — O(n) guaranteed</summary>

Every lexer is a hand-written finite state machine:

```
┌─────────────────────────────────────────────────────────────┐
│                    State Machine Lexer                       │
│                                                              │
│  ┌─────────┐   char    ┌─────────┐   char    ┌─────────┐   │
│  │ INITIAL │ ────────► │ STRING  │ ────────► │ ESCAPE  │   │
│  │ STATE   │           │ STATE   │           │ STATE   │   │
│  └─────────┘           └─────────┘           └─────────┘   │
│      │                      │                     │         │
│      │ emit                 │ emit                │ emit    │
│      ▼                      ▼                     ▼         │
│  [Token]               [Token]               [Token]        │
└─────────────────────────────────────────────────────────────┘
```

**Key properties:**
- Single character lookahead (O(n) guaranteed)
- No backtracking (no ReDoS possible)
- Immutable state (thread-safe)
- Local variables only (no shared mutable state)

</details>

<details>
<summary><strong>Thread Safety</strong> — Free-threading ready</summary>

All public APIs are thread-safe:
- Lexers use only local variables during tokenization
- Formatter state is immutable
- Registry uses `functools.cache` for memoization
- Module declares itself safe for free-threading (PEP 703)

</details>

---

## Performance

On a 10,000-line Python file:

- **Tokenize** — ~12ms
- **Highlight** — ~18ms
- **Parallel highlighting** — Run `python benchmarks/benchmark_parallel.py` to see scaling on your machine. Example with 100 code blocks on 8-core:

  ```
    Threads    Time      Speedup
    1          0.04s     1.00x
    2          0.02s     1.61x
    4          0.02s     2.53x
    8          0.02s     2.10x
  ```

---

## Documentation

📚 **[lbliii.github.io/rosettes](https://lbliii.github.io/rosettes/)**

| Section | Description |
|---------|-------------|
| [Get Started](https://lbliii.github.io/rosettes/docs/get-started/) | Installation and quickstart |
| [Highlighting](https://lbliii.github.io/rosettes/docs/highlighting/) | Core highlighting APIs |
| [Styling](https://lbliii.github.io/rosettes/docs/styling/) | CSS classes and themes |
| [Reference](https://lbliii.github.io/rosettes/docs/reference/) | Complete API documentation |
| [About](https://lbliii.github.io/rosettes/docs/about/) | Architecture and design |

---

## Development

```bash
git clone https://github.com/lbliii/rosettes.git
cd rosettes
uv sync --group dev
pytest
```

**Run parallel benchmark** (free-threading scaling demo):

```bash
python benchmarks/benchmark_parallel.py
```

---

## License

MIT License — see [LICENSE](LICENSE) for details.
