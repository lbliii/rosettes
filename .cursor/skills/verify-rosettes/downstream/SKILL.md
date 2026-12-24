---
name: verify-rosettes-downstream
description: Verify Rosettes from the downstream consumer persona - Rosettes fixture, formatter, and registry contracts, and the Patitas, Furatena ci-fast, and Chirp test suites run against this Rosettes checkout in temporary worktrees.
---

# Verify Rosettes - Downstream Consumer Persona

Downstream packages use rosettes: Patitas through patitas[syntax] (rosettes>=0.2.1), Furatena through patitas[syntax]>=0.7.3 and a direct import, and Chirp through patitas[syntax] and its devtools (as of 2026-12-24). Kida does not depend on rosettes directly.

## Deterministic check (pass/fail gate)

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py downstream --patitas /Users/lbeezr/Developer/patitas --furatena /Users/lbeezr/Developer/furatena --chirp /Users/lbeezr/Developer/chirp --run-id <run-id>
~~~

1. Rosettes fixture, formatter, and registry contract suites pass.
2. For each downstream path given: create a detached temporary worktree of upstream/main (or origin/main), run uv sync --group dev, install this Rosettes checkout editable with uv pip install --no-deps -e, and confirm the downstream environment imports rosettes from this checkout.
3. Patitas: confirm Markdown(highlight=True) renders rosettes markup, then run the Patitas suite with -m "not slow". Furatena: the ci-fast pytest paths read from Furatena's Makefile, with -m "not browser". Chirp: pytest -m "not slow".
4. Remove the temporary worktrees and assert they are gone.

Without a downstream path, that downstream is skipped and the report notes the skip.

Evidence: .verify-artifacts/downstream/<run-id>/.

## Advisory critique rubric (report only, not a gate)

- **Upgrade clarity:** does CHANGELOG.md explain token or class changes for downstream maintainers?
- **Markup contracts:** do wrapper or class changes affect Patitas, Furatena, or Chirp stylesheets?
- **Pin ranges:** does the change require downstreams to move their rosettes pins?

See [../features/downstream.md](../features/downstream.md).
