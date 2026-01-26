.PHONY: setup format lint test run

setup:
	pip install -e .[dev]

format:
	ruff check --fix .
	black .

lint:
	ruff check .
	black --check .

test:
	pytest

run:
	streamlit run app.py
