---
name: verify-rosettes
description: End-to-end verification of Rosettes (pure-Python syntax highlighter) across four personas - author and theme, framework integrator, security reviewer, and downstream consumer (Patitas with the syntax extra, Furatena ci-fast, and Chirp). Use before merging changes to lexers, token fixtures, formatters, escaping, themes, the registry, parallelism, or the public API.
---

# Verify Rosettes

Project-local verification skill for Rosettes, organized by persona. Each persona has two layers:

1. **Deterministic pass/fail checks:** real Python API calls against this checkout's src/rosettes, the repo's own pytest suites and committed token fixtures, and downstream test suites run against this checkout. All driven by one helper script.
2. **Advisory critique rubric:** what that persona would find confusing, slow, unsafe, or broken. Reported as commentary, never a silent merge blocker.

The personas come from the code: authors and theme owners who care about tokens, HTML classes, hl_lines, and palette CSS (lexers/, formatters/, themes/); integrators embedding highlight(), highlight_many(), and the registries (\_registry.py, \_formatter_registry.py, \_parallel.py); security reviewers of HTML escaping (\_escape.py) and pathological inputs (tests/security/); and downstream packages that use rosettes (patitas[syntax], Furatena, Chirp).

## Persona skills (nested)

- **Author and theme (languages, tokens, HTML classes, line highlighting, palettes and CSS):** [author/SKILL.md](author/SKILL.md)
- **Framework integrator (API, registries, batch highlighting, content hashes, thread safety with the GIL off):** [integrator/SKILL.md](integrator/SKILL.md)
- **Security reviewer (escaping of highlighted output, pathological inputs):** [security/SKILL.md](security/SKILL.md)
- **Downstream consumer (Patitas with the syntax extra, Furatena ci-fast, Chirp):** [downstream/SKILL.md](downstream/SKILL.md)

Feature map index: [features/README.md](features/README.md).

## Merge bar

- **BLOCKER (holds merge):** any deterministic check fails; committed token fixtures no longer match; highlighted HTML emits source markup as tags; threaded highlighting produces inconsistent output; public API, CSS class, or downstream failures caused by the change.
- **FOLLOW-UP (do not hold merge):** advisory critique findings, and failures already present on origin/main. Compare downstream failures with the same downstream suite run against the published rosettes before blaming the branch.

## Launch

- **Environment:** Python 3.14t. In a fresh worktree run uv sync --group dev --python 3.14t (plain uv sync can pick a non-free-threaded interpreter when PYTHON_GIL=0 is set). The helper sets PYTHON_GIL=0 for every subprocess.
- **No server:** Rosettes is a library, so verification starts no server and uses no port. Never touch port 8140 or processes you did not start.
- **Fixtures:** snippets are strings or files in temporary directories created by the helper; tracked files are never edited. Never regenerate tests/fixtures to make a check pass.

## Doctor

~~~sh
PYTHON_GIL=0 uv run --no-sync python -c "import sys, rosettes; print(rosettes.__file__, rosettes.__version__, sys._is_gil_enabled())"   # this checkout's src/rosettes, 0.2.x, False
git rev-parse --short HEAD
~~~

## Drive

~~~sh
make verify-personas                         # author, integrator, security, downstream (rosettes contract suites only)
make verify-personas PATITAS=/Users/lbeezr/Developer/patitas FURATENA=/Users/lbeezr/Developer/furatena CHIRP=/Users/lbeezr/Developer/chirp
# or one persona:
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py author
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py integrator
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py security
PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py downstream --patitas <patitas checkout> --furatena <furatena checkout> --chirp <chirp checkout>
~~~

Exit code 0 means every deterministic check passed. Then apply the persona's critique rubric to the evidence.

## Evidence

- .verify-artifacts/<persona>/<run-id>/ (gitignored): report.md, report.json, driver output (*-api.txt), and pytest logs.
- Proof standards: drive the public Python API, capture inputs and resulting HTML or tokens, check side effects (escaping, timings, fixture matches), and keep evidence after cleanup.

## Cleanup

- The helper removes its temporary fixture directories and downstream worktrees in finally blocks (git worktree remove --force on the temporary path only). The author and downstream personas assert the temporary paths are gone. Evidence stays.
- Never kill by process name. Never modify the Patitas, Furatena, or Chirp checkouts.

## Helpers

- scripts/verify/persona_checks.py - executable; --help lists personas and options. --run-id names the evidence directory; --out overrides it.

## Gotchas

- Unknown languages raise LookupError.
- The adaptive "github" palette has generate_css() but no to_css_vars().
- show_linenos=True currently returns the same output as show_linenos=False (dded9bd); the author persona records this as a note.
- The env lexer drops some whitespace characters such as U+00A0, so the property test tests/properties/test_lexer_invariants.py::test_token_concatenation_reconstructs_input[env] can fail once Hypothesis stores that example in .hypothesis/.
- tests/security/test_redos.py::test_lexer_linear_scaling compares wall-clock times and can fail on a loaded machine. The security persona reruns only that test once and records the rerun in its notes.
- Chirp's origin is the fork lbeezr/chirp; the helper prefers upstream/main and falls back to origin/main.
- uv sync may rewrite the tracked src/rosettes.egg-info/PKG-INFO; do not commit that change.

## Maintenance loop

Run /maintain-verification-skill periodically to keep the feature map aligned with new languages, formatters, palettes, and downstream consumers.
