---
name: verify-rosettes-security
description: Verify Rosettes from the security reviewer persona - escaping of highlighted HTML for every language, and pathological inputs that could make highlighting slow.
---

# Verify Rosettes - Security Reviewer Persona

A security reviewer checks that untrusted code cannot inject markup through highlighted output, and that crafted inputs cannot make highlighting slow.

## Deterministic check (pass/fail gate)

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py security --run-id <run-id>
~~~

Checks: for all languages, hostile markup in code produces only div, pre, code, and span tags and no raw <script or <img; no event-handler attributes are created; the escaped text decodes back to the source; the pygments class style also escapes markup; seven pathological inputs (quotes and escapes, deep parentheses, nested comments, operators, a long line, an unclosed string, angle brackets) highlight within 5 seconds for every language; security suites pass (tests/security, tests/formatters/test_escaping.py). If the only failure is test_lexer_linear_scaling, that timing test is rerun alone and the rerun is recorded.

Evidence: .verify-artifacts/security/<run-id>/.

## Advisory critique rubric (report only, not a gate)

- **Escaping coverage:** are new formatters, wrappers, attributes (data-language, css_class), and line-number markup escaped?
- **Performance cliffs:** do timings for pathological inputs regress against earlier runs?
- **Terminal output:** can untrusted code inject ANSI sequences through the terminal formatter?

See [../features/security.md](../features/security.md).
