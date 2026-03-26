PYTHON ?= python
PIP ?= $(PYTHON) -m pip
NPM ?= npm

.PHONY: install install-backend install-frontend backend frontend dev test smoke lint clean

install: install-backend install-frontend

install-backend:
	$(PIP) install -e ".[dev,web]"

install-frontend:
	cd frontend && $(NPM) ci

backend:
	novelwriter serve --host 127.0.0.1 --port 8000

frontend:
	cd frontend && $(NPM) run dev -- --host 127.0.0.1 --port 5173 --strictPort

dev:
	@echo "Run backend and frontend in separate terminals:"
	@echo "  make backend"
	@echo "  make frontend"

test:
	pytest

smoke:
	novelwriter smoke

lint:
	ruff check src tests
	black --check src tests

clean:
	rm -rf .pytest_cache .ruff_cache build dist *.egg-info
	rm -rf frontend/dist frontend/node_modules
