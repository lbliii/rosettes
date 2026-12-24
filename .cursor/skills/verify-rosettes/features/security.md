# Security reviewer

A reviewer who checks that highlighted output from untrusted code is safe and that highlighting stays fast.

## Sub-features

- HTML escaping of source text.
- Wrapper and attribute output.
- Pathological inputs and linear scaling.
- Terminal formatter output.

## How to get to it (user POV)

The reviewer highlights hostile code in every language and inspects the HTML, then times pathological inputs.

## Driving it with persona_checks.py

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py security
~~~

Runs a security driver over all languages, then the security and escaping pytest suites.

## Gotchas

- test_lexer_linear_scaling is timing-based and can fail on a loaded machine; the persona reruns it once.
