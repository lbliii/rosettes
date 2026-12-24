# Downstream consumer

A package that uses rosettes, directly or through patitas[syntax]: Patitas, Furatena, and Chirp.

## Sub-features

- Rosettes fixture, formatter, and registry contracts.
- Patitas highlight=True rendering.
- Furatena and Chirp suites as integration checks.

## How to get to it (user POV)

A downstream maintainer upgrades rosettes and runs their own tests; a Rosettes maintainer checks output contracts before release.

## Driving it with persona_checks.py

~~~sh
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py downstream --patitas /Users/lbeezr/Developer/patitas --furatena /Users/lbeezr/Developer/furatena --chirp /Users/lbeezr/Developer/chirp
~~~

Runs Rosettes contract suites, then builds temporary detached downstream worktrees, swaps in this Rosettes checkout, and runs their suites.

## Gotchas

- Chirp's origin is the fork lbeezr/chirp; upstream/main is preferred.
- Furatena's ci-fast list is read from its Makefile.
- The editable install uses --no-deps.
