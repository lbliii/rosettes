# Framework integrator

A framework or tool author who embeds Rosettes, highlights many blocks, and highlights concurrently.

## Sub-features

- highlight, tokenize, highlight_many, tokenize_many.
- Language and formatter registries.
- content_hash cache keys.
- Thread safety on free-threaded Python.

## How to get to it (user POV)

The integrator installs rosettes, highlights code blocks while rendering documents, and may highlight from several threads.

## Driving it with persona_checks.py

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py integrator
~~~

Runs an API driver (registries, batch APIs, hashes, 8-thread highlighting), then the integrator pytest suites.

## Gotchas

- Unknown languages raise LookupError; Patitas checks supports_language() before highlighting.
