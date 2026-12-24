# Rosettes Makefile
# Wraps uv commands to ensure Python 3.14t is used

PYTHON_VERSION ?= 3.14t
VENV_DIR ?= .venv

.PHONY: all help setup install install-docs verify-personas test test-cov bench lint lint-fix format ty clean shell docs docs-serve build publish release gh-release

all: help

help:
	@echo "Rosettes Development CLI"
	@echo "========================"
	@echo "Python Version: $(PYTHON_VERSION)"
	@echo ""
	@echo "Available commands:"
	@echo "  make setup      - Create virtual environment with Python $(PYTHON_VERSION)"
	@echo "  make install    - Install dependencies in development mode"
	@echo "  make install-docs - Install docs dependencies (site/publisher.txt)"
	@echo "  make test       - Run the test suite"
	@echo "  make test-cov   - Run tests with coverage report"
	@echo "  make verify-personas - Run persona verification checks (PATITAS=..., FURATENA=..., CHIRP=... adds downstream suites)"
	@echo "  make bench      - Run benchmarks"
	@echo "  make lint       - Run ruff linter"
	@echo "  make lint-fix   - Run ruff linter with auto-fix"
	@echo "  make format     - Run ruff formatter"
	@echo "  make ty         - Run ty type checker (fast, Rust-based)"
	@echo "  make docs       - Build documentation site (see docs/architecture-guide.md)"
	@echo "  make docs-serve - Start dev server for docs (see docs/architecture-guide.md)"
	@echo "  make build      - Build distribution packages"
	@echo "  make publish    - Publish to PyPI (uses .env for token)"
	@echo "  make release    - Build and publish in one step"
	@echo "  make gh-release - Create GitHub release (triggers PyPI via workflow), uses site release notes"
	@echo "  make clean      - Remove venv, build artifacts, and caches"
	@echo "  make shell      - Start a shell with the environment activated"

setup:
	@echo "Creating virtual environment with Python $(PYTHON_VERSION)..."
	uv venv --python $(PYTHON_VERSION) $(VENV_DIR)

install:
	@echo "Installing dependencies..."
	@if [ ! -d "$(VENV_DIR)" ]; then \
		echo "Error: $(VENV_DIR) not found. Run 'make setup' first."; \
		exit 1; \
	fi
	@bash -c 'source "$(VENV_DIR)/bin/activate" && uv sync --active --group dev --frozen'

install-docs:
	@echo "Installing docs dependencies (site/publisher.txt)..."
	test -x .publisher/.venv/bin/python || uv venv --python 3.14t .publisher/.venv
	uv pip install --python .publisher/.venv/bin/python -r site/publisher.txt
	uv pip check --python .publisher/.venv/bin/python

verify-personas:
	PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py author
	PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py integrator
	PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py security
	PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py downstream $(if $(PATITAS),--patitas $(PATITAS),) $(if $(FURATENA),--furatena $(FURATENA),) $(if $(CHIRP),--chirp $(CHIRP),)

test:
	uv run pytest

test-cov:
	uv run pytest --cov=src/rosettes --cov-report=term-missing

bench:
	@echo "Running benchmarks..."
	uv run python -m benchmarks

lint:
	@echo "Running ruff linter..."
	uv run ruff check src/ tests/

lint-fix:
	@echo "Running ruff linter with auto-fix..."
	uv run ruff check src/ tests/ --fix

format:
	@echo "Running ruff formatter..."
	uv run ruff format src/ tests/

ty:
	@echo "Running ty type checker (Astral, Rust-based)..."
	uv run ty check src/rosettes/

docs: install-docs
	@echo "Building documentation site..."
	PYTHON_GIL=0 .publisher/.venv/bin/fura --app-root site build --full

docs-serve: install-docs
	@echo "Starting documentation dev server..."
	PYTHON_GIL=0 .publisher/.venv/bin/fura --app-root site serve

# =============================================================================
# Build & Release
# =============================================================================

build:
	@echo "Building distribution packages..."
	rm -rf dist/
	uv build
	@echo "✓ Built:"
	@ls -la dist/

publish:
	@echo "Publishing to PyPI..."
	@if [ -f .env ]; then \
		export $$(cat .env | xargs) && uv publish; \
	else \
		echo "Warning: No .env file found, trying without token..."; \
		uv publish; \
	fi

release: build publish
	@echo "✓ Release complete"

# Create GitHub release from site release notes; triggers python-publish workflow → PyPI
# Strips YAML frontmatter (--- ... ---) from notes before passing to gh
gh-release:
	@VERSION=$$(grep '^version = ' pyproject.toml | sed 's/version = "\(.*\)"/\1/'); \
	PROJECT=$$(grep '^name = ' pyproject.toml | sed 's/name = "\(.*\)"/\1/'); \
	NOTES="site/content/releases/$$VERSION.md"; \
	if [ ! -f "$$NOTES" ]; then echo "Error: $$NOTES not found"; exit 1; fi; \
	echo "Creating release v$$VERSION for $$PROJECT..."; \
	git push origin main 2>/dev/null || true; \
	git push origin v$$VERSION 2>/dev/null || true; \
	awk '/^---$$/{c++;next}c>=2' "$$NOTES" | gh release create v$$VERSION \
		--title "$$PROJECT $$VERSION" \
		-F -; \
	echo "✓ GitHub release v$$VERSION created (PyPI publish will run via workflow)"

# =============================================================================
# Cleanup
# =============================================================================

clean:
	rm -rf $(VENV_DIR)
	rm -rf build/ dist/ *.egg-info src/*.egg-info
	rm -rf site/public
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ty_cache" -exec rm -rf {} + 2>/dev/null || true

shell:
	@echo "Activating environment with GIL disabled..."
	@bash -c 'source $(VENV_DIR)/bin/activate && export PYTHON_GIL=0 && echo "✓ venv active, GIL disabled" && exec bash'

