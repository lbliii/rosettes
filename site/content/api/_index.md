---
title: Rosettes Python modules
nav_title: API
description: Look up the Python modules behind each formatter, language lexer and theme.
draft: false
weight: 40
lang: en
type: doc
cascade:
  type: doc
  nav_root: true
menu:
  main:
    weight: 40
icon: code
---

# Rosettes Python modules

This index follows the source on the main branch. It can include changes since
the last release. For examples tested with Rosettes 0.2.0, see the
[guide to the public API](/docs/reference/api/).

## Modules

:::{child-cards}
:columns: 1
:include: sections
:fields: title, description
:::

## Quick Links

| Module | Description |
|--------|-------------|
| [`rosettes`](./rosettes/) | Main package — `highlight()`, `tokenize()`, `highlight_many()` |
| [`rosettes.formatters`](./rosettes/formatters/) | HTML, terminal and plain text |
| [`rosettes.lexers`](./rosettes/lexers/) | Language lexer state machines |
| [`rosettes.themes`](./rosettes/themes/) | Theme and palette definitions |

## Find a lexer by language

If a token has the wrong color, start with the [token types](/docs/reference/token-types/).
If the token itself is wrong, open the lexer for the language you passed to `tokenize()`.

- **Python and scientific computing** · [Python](./rosettes/lexers/python_sm/) · [Julia](./rosettes/lexers/julia_sm/) · [R](./rosettes/lexers/r_sm/) · [Stan](./rosettes/lexers/stan_sm/) · [Mojo](./rosettes/lexers/mojo_sm/) · [Triton](./rosettes/lexers/triton_sm/) · [CUDA](./rosettes/lexers/cuda_sm/)
- **Web pages and templates** · [HTML](./rosettes/lexers/html_sm/) · [CSS](./rosettes/lexers/css_sm/) · [JavaScript](./rosettes/lexers/javascript_sm/) · [TypeScript](./rosettes/lexers/typescript_sm/) · [Jinja](./rosettes/lexers/jinja_sm/) · [Kida](./rosettes/lexers/kida_sm/) · [PHP](./rosettes/lexers/php_sm/) · [Markdown](./rosettes/lexers/markdown_sm/) · [XML](./rosettes/lexers/xml_sm/)
- **Data and protocols** · [CSV](./rosettes/lexers/csv_sm/) · [GraphQL](./rosettes/lexers/graphql_sm/) · [HTTP](./rosettes/lexers/http_sm/) · [JSON](./rosettes/lexers/json_sm/) · [Protobuf](./rosettes/lexers/protobuf_sm/) · [SQL](./rosettes/lexers/sql_sm/) · [TOML](./rosettes/lexers/toml_sm/) · [YAML](./rosettes/lexers/yaml_sm/)
- **Shells and configuration** · [Bash](./rosettes/lexers/bash_sm/) · [PowerShell](./rosettes/lexers/powershell_sm/) · [Dockerfile](./rosettes/lexers/dockerfile_sm/) · [.env](./rosettes/lexers/env_sm/) · [CUE](./rosettes/lexers/cue_sm/) · [HCL](./rosettes/lexers/hcl_sm/) · [INI](./rosettes/lexers/ini_sm/) · [Makefile](./rosettes/lexers/makefile_sm/) · [Nginx](./rosettes/lexers/nginx_sm/) · [Pkl](./rosettes/lexers/pkl_sm/)
- **Systems programming** · [C](./rosettes/lexers/c_sm/) · [C++](./rosettes/lexers/cpp_sm/) · [Go](./rosettes/lexers/go_sm/) · [Nim](./rosettes/lexers/nim_sm/) · [Rust](./rosettes/lexers/rust_sm/) · [Solidity](./rosettes/lexers/solidity_sm/) · [V](./rosettes/lexers/v_sm/) · [Zig](./rosettes/lexers/zig_sm/)
- **Application languages** · [Clojure](./rosettes/lexers/clojure_sm/) · [C#](./rosettes/lexers/csharp_sm/) · [Dart](./rosettes/lexers/dart_sm/) · [Elixir](./rosettes/lexers/elixir_sm/) · [Gleam](./rosettes/lexers/gleam_sm/) · [Groovy](./rosettes/lexers/groovy_sm/) · [Haskell](./rosettes/lexers/haskell_sm/) · [Java](./rosettes/lexers/java_sm/) · [Kotlin](./rosettes/lexers/kotlin_sm/) · [Lua](./rosettes/lexers/lua_sm/) · [Perl](./rosettes/lexers/perl_sm/) · [Ruby](./rosettes/lexers/ruby_sm/) · [Scala](./rosettes/lexers/scala_sm/) · [Swift](./rosettes/lexers/swift_sm/)
- **Text and changes** · [Diff](./rosettes/lexers/diff_sm/) · [Merge](./rosettes/lexers/merge_sm/) · [Plain text](./rosettes/lexers/plaintext_sm/) · [Tree](./rosettes/lexers/tree_sm/)

## See Also

- [[docs/reference/api|Hand-written API Reference]] — Curated API documentation with examples
- [[docs/reference/token-types|Token Types]] — Complete TokenType enum reference
- [[docs/reference/languages|Supported Languages]] — Language names and aliases
