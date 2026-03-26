PYTHON ?= python
PIP ?= $(PYTHON) -m pip
NPM ?= npm

.PHONY: install install-backend install-frontend backend frontend dev test test-frontend smoke lint clean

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

clean:
	rm -rf .pytest_cache .ruff_cache .tox build dist *.egg-info
	rm -rf frontend/dist frontend/node_modules
