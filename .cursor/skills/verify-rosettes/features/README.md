# verify-rosettes feature map

Maintained verification source for Rosettes, organized by persona. Each persona has a deterministic pass/fail check (scripts/verify/persona_checks.py <persona>) and an advisory critique rubric that never blocks on its own.

## Isolation and safety

- Rosettes verification starts no server and uses no port. Never touch port 8140.
- Store proof artifacts in .verify-artifacts/<persona>/<run-id>/ (gitignored).
- Downstream runs use detached temporary worktrees; never modify the Patitas, Furatena, or Chirp checkouts.

## Driving conventions

- Run with PYTHON_GIL=0 so free-threading behavior is exercised.
- Drive the public Python API (rosettes.__all__), not private internals.
- Temporary fixture directories are removed by the helper.

## Proof and skip reporting

- Record persona, commit SHA, command, and artifact path with every proof.
- Report skipped or unproven surfaces explicitly.

## Feature entry contract

Each persona feature file starts with an H1 title and one-paragraph summary, followed by exactly four H2 sections: Sub-features, How to get to it (user POV), Driving it with persona_checks.py, Gotchas.

## Personas

- [Author and theme](./author.md) - tokens, HTML classes, line highlighting, palettes and CSS.
- [Framework integrator](./integrator.md) - API, registries, batch highlighting, hashes, threads.
- [Security reviewer](./security.md) - escaping, pathological inputs.
- [Downstream consumer](./downstream.md) - Patitas, Furatena, and Chirp suites.
