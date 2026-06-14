.PHONY: install dev install-dev lint test run clean build docker-build quality

install:
	pip install -r requirements.txt

install-dev: install
	pip install -r requirements-dev.txt

lint:
	black --check --line-length=100 src/ tests/
	isort --check-only --profile=black src/ tests/
	flake8 --max-line-length=100 src/ tests/
	mypy --ignore-missing-imports src/

format:
	black --line-length=100 src/ tests/
	isort --profile=black src/ tests/

test:
	pytest --cov=src --cov-report=term-missing --cov-report=html

run:
	python -m pipeline.run

build:
	python -m build

docker-build:
	docker compose build

quality:
	python -m src.quality.checks

clean:
	rm -rf build/ dist/ *.egg-info .pytest_cache/ .mypy_cache/
	rm -rf data/staging/* data/warehouse/*.db
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

.PHONY: dev
dev: install-dev lint test run
