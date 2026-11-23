PYTHON  = uv run python3
CONFIG  = config.json
MAIN    = -m src

MYPY_FLAGS := --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	--disallow-untyped-defs --check-untyped-defs

.PHONY: install run debug clean lint

install:
	uv sync
	uv pip install flake8 mypy pytest

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	find . -type d -name "__pycache__" -not -path "./.venv/*" -exec rm -rf {} +
	find . -type d \( -name ".mypy_cache" -o -name ".pytest_cache" \) \
		-not -path "./.venv/*" -exec rm -rf {} +
	find . -type f -name "*.pyc" -not -path "./.venv/*" -delete

lint:
	flake8 .
	uv run mypy . $(MYPY_FLAGS)
