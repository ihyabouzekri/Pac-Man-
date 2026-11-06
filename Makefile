run:
	uv run python3 -m src config.json

clean:
	rm -rf src/__pycache__
	rm -rf mazegenerator/__pycache__