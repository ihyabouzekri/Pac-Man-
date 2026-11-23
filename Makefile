run:
	uv run python3 src/pac-man.py config.json

clean:
	rm -rf src/__pycache__
	rm -rf mazegenerator/__pycache__