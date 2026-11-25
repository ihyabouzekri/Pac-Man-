PYTHON  = uv run python3
CONFIG  = config.json
MAIN    = pac-man.py

MYPY_FLAGS = --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

install:
	pip install uv
	uv sync

run:
	$(PYTHON) $(MAIN) $(CONFIG)

package:
	uv pip install pyinstaller
	uv run pyinstaller --noconfirm --onedir --name pacman $(MAIN)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	rm -rf .mypy_cache
	rm -rf mazegenerator/__pycache__
	rm -rf src/__pycache__

lint:
	uv run flake8 .
	uv run mypy . $(MYPY_FLAGS)

.PHONY: install run debug clean lint
