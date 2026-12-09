PYTHON ?= python
VENV := .venv

ifeq ($(OS),Windows_NT)
    BIN := $(VENV)/Scripts
else
    BIN := $(VENV)/bin
endif

.PHONY: setup lint typecheck test check reproduce run-e1 run-e2 run-e3 run-e4 run-e5 run-e6 gate demo-gate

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

run-e1:
	$(BIN)/python -m harnessops.experiments.e1 run

run-e2:
	$(BIN)/python -m harnessops.experiments.e2 run

run-e3:
	$(BIN)/python -m harnessops.experiments.e3 run

run-e4:
	$(BIN)/python -m harnessops.experiments.e4 run

run-e5:
	$(BIN)/python -m harnessops.experiments.e5 run

run-e6:
	$(BIN)/python -m harnessops.experiments.e6 run

gate:
	$(BIN)/python -m harnessops.release.gate $(CANDIDATE)

demo-gate:
	$(BIN)/python -m harnessops.release.demo

reproduce:
	$(BIN)/python -m harnessops.experiments.reproduce $(TARGET)
