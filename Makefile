default: help

JSCPD ?= npx --yes jscpd@5.4.4
MODEL ?=
CONDITION ?=
AGENTS_MD ?=
TASKS ?=
LIMIT ?=
MAX_SAMPLES ?=
TIMEOUT ?=

.PHONY: help
help: # Show help for each Makefile recipe
	@grep -E '^[a-zA-Z0-9_-]+:.*#' Makefile | sort | while read -r l; do printf "\033[1;32m$$(echo $$l | cut -f 1 -d':')\033[00m:$$(echo $$l | cut -f 2- -d'#')\n"; done

.PHONY: install
install: # Install dependencies into the virtual environment
	uv sync

.PHONY: format
format: # Format Python and Markdown files
	uv run --locked ruff check --fix .
	uv run --locked ruff format .
	uv run --locked rumdl fmt . .agents

.PHONY: check
check: # Run all linters, type checks, dead code, clone, and policy checks
	uv lock --check
	uv run --locked ruff check .
	uv run --locked ruff format --check .
	uv run --locked ty check
	uv run --locked vulture
	uv run --locked rumdl check . .agents
	git ls-files -co --exclude-standard -z '*.yaml' '*.yml' | xargs -0 uv run --locked yamllint -s
	git ls-files -co --exclude-standard -z | uv run --locked python scripts/check_files.py
	$(JSCPD) .

.PHONY: test
test: # Run pytest test suite
	uv run --locked pytest -q

.PHONY: run
run: # Run Terminal-Bench 2.0 with Pi on Modal (MODEL=... CONDITION=... LIMIT=... TASKS=... TIMEOUT=...)
	@set -a; [ ! -f .envrc ] || . ./.envrc; set +a; \
	uv run --locked python -m agents_md_analysis.run \
		$(if $(MODEL),--model $(MODEL)) \
		$(if $(CONDITION),--condition $(CONDITION)) \
		$(if $(AGENTS_MD),--agents-md $(AGENTS_MD)) \
		$(if $(TASKS),--task-names $(TASKS)) \
		$(if $(LIMIT),--limit $(LIMIT)) \
		$(if $(MAX_SAMPLES),--max-samples $(MAX_SAMPLES)) \
		$(if $(TIMEOUT),--timeout $(TIMEOUT))

.PHONY: view
view: # Browse .eval logs in results/ on http://127.0.0.1:7575
	uv run --locked inspect view --log-dir results --host 127.0.0.1 --port 7575

.PHONY: summary
summary: # Print status and accuracy across .eval logs in results/
	uv run --locked python scripts/summarize_results.py

.PHONY: modal-cleanup
modal-cleanup: # Terminate Modal sandboxes created by Inspect
	@set -a; [ ! -f .envrc ] || . ./.envrc; set +a; \
	uv run --locked inspect sandbox cleanup modal

.PHONY: clean
clean: # Remove Python and tool caches while keeping results/
	@find src scripts tests -type d -name __pycache__ -prune -exec rm -rf {} +
	@rm -rf .ruff_cache .pytest_cache .rumdl_cache
