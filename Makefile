PYTHON ?= python
VENV := .venv

ifeq ($(OS),Windows_NT)
    BIN := $(VENV)/Scripts
else
    BIN := $(VENV)/bin
endif

.PHONY: setup lint typecheck test check reproduce

setup: $(VENV)
	$(BIN)/python -m pip install --upgrade pip
	$(BIN)/python -m pip install -e ".[dev]"

$(VENV):
	$(PYTHON) -m venv $(VENV)

lint:
	$(BIN)/ruff check .

typecheck:
	$(BIN)/mypy harnessops

test:
	$(BIN)/pytest

check: lint typecheck test

reproduce:
	$(error reproduce is not implemented yet: one-command table regeneration is stubbed for a later milestone)
