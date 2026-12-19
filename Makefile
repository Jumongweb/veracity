.PHONY: check lint test schemas
check: lint test
lint:
	ruff check src tests scripts
test:
	pytest -q
schemas:
	python scripts/export_schemas.py
