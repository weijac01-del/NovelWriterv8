PYTHON ?= python
PIP ?= $(PYTHON) -m pip
NPM ?= npm

.PHONY: install install-backend install-frontend backend frontend dev test test-frontend smoke lint clean test-guardrails

# ---- Windows note ----
# This Makefile requires a Unix-like shell (bash/zsh/Git Bash).
# On Windows without bash, use the PowerShell equivalents instead:
#   Backend:       .\scripts\run\backend.ps1
#   Frontend:      .\scripts\run\frontend.ps1
#   Dev (both):    .\scripts\dev\up.ps1
#   Tests:         .\scripts\test\python.ps1
#   Full setup:    .\scripts\setup_and_run_novelwriter.ps1
# ----------------------

install: install-backend install-frontend

install-backend:
	$(PIP) install -r requirements-dev.txt

install-frontend:
	cd frontend && $(NPM) ci

backend:
	./scripts/run/backend.sh

frontend:
	./scripts/run/frontend.sh

dev:
	./scripts/dev/up.sh

test:
	./scripts/test/python.sh

test-frontend:
	cd frontend && $(NPM) test

smoke:
	novelwriter smoke

lint:
	ruff check src tests
	black --check src tests

test-guardrails:
	pytest tests/guardrails/ -v

clean:
	rm -rf .pytest_cache .ruff_cache .tox build dist *.egg-info
	rm -rf frontend/dist frontend/node_modules
