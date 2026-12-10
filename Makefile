PYTHON ?= python
VENV := .venv

ifeq ($(OS),Windows_NT)
    VENV_PY := $(VENV)/Scripts/python.exe
else
    VENV_PY := $(VENV)/bin/python
endif

# Use the venv interpreter if it exists; otherwise the active Python (CI/Colab).
ifeq ($(wildcard $(VENV_PY)),)
    RUN := $(PYTHON)
else
    RUN := $(VENV_PY)
endif

.PHONY: setup lint typecheck test check reproduce run-e1 run-e2 run-e3 run-e4 run-e5 run-e6 gate demo-gate

setup: $(VENV)
	$(VENV_PY) -m pip install --upgrade pip
	$(VENV_PY) -m pip install -e ".[dev]"

$(VENV):
	$(PYTHON) -m venv $(VENV)

lint:
	$(RUN) -m ruff check .

typecheck:
	$(RUN) -m mypy harnessops

test:
	$(RUN) -m pytest

check: lint typecheck test

run-e1:
	$(RUN) -m harnessops.experiments.e1 run

run-e2:
	$(RUN) -m harnessops.experiments.e2 run

run-e3:
	$(RUN) -m harnessops.experiments.e3 run

run-e4:
	$(RUN) -m harnessops.experiments.e4 run

run-e5:
	$(RUN) -m harnessops.experiments.e5 run

run-e6:
	$(RUN) -m harnessops.experiments.e6 run

gate:
	$(RUN) -m harnessops.release.gate $(CANDIDATE)

demo-gate:
	$(RUN) -m harnessops.release.demo

reproduce:
	$(RUN) -m harnessops.experiments.reproduce $(TARGET)
