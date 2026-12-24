---
name: verify-rosettes-integrator
description: Verify Rosettes from the framework integrator persona - the public API, language and formatter registries, batch highlighting, content hashes, and thread safety with the GIL off.
---

# Verify Rosettes - Framework Integrator Persona

A framework integrator embeds Rosettes in a Markdown parser, site generator, or docs tool (Patitas, Furatena, Chirp), highlights many blocks, caches results, and highlights from several threads.

## Deterministic check (pass/fail gate)

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py integrator --run-id <run-id>
~~~

Checks: the interpreter runs free-threaded; highlight() works; list_formatters() includes html, terminal, and null; supports_language() distinguishes known and unknown languages; unknown languages raise LookupError; highlight_many() preserves order and matches highlight(); tokenize_many() matches tokenize(); content_hash() is stable and changes with the code; get_lexer() returns the cached lexer for a language and its alias; 8 threads x 150 highlights across 8 languages give consistent output; integrator suites pass (registry, thread safety, parallel, content hash, types, profiling, formatter registry).

Evidence: .verify-artifacts/integrator/<run-id>/.

## Advisory critique rubric (report only, not a gate)

- **API stability:** does the change touch names in rosettes.__all__?
- **Unknown languages:** do downstream callers handle LookupError for unsupported fence languages?
- **Free-threading:** is new state per-call, cached immutably, or guarded?
- **Batch behavior:** do highlight_many() results match single calls with hl_lines and show_linenos?

See [../features/integrator.md](../features/integrator.md).
