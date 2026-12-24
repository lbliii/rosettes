# Rosettes Agent Guide

Rosettes is a pure-Python syntax highlighter. Start with [README.md](README.md) and [docs/architecture-guide.md](docs/architecture-guide.md).

- Setup: `uv sync --group dev --python 3.14t`. Tests: `PYTHON_GIL=0 uv run pytest`. Lint: `make lint`. Types: `make ty`.
- Principles: `docs/PRODUCT.md`, `docs/DESIGN.md`, `SECURITY.md`.
- Verify skill: `.cursor/skills/verify-rosettes/SKILL.md` (Codex symlink at `.agents/skills/verify-rosettes`); run `make verify-personas`.
- CI baseline: `docs/maintenance/BASELINE.md`.
- Never regenerate `tests/fixtures/**/*.tokens.json` to make tests pass.
