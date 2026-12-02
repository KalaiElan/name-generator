.PHONY: install dev test lint run docker
install:
	python -m pip install -r requirements.txt

dev:
	python -m pip install -r requirements-dev.txt

test:
	pytest

lint:
	ruff check app tests

run:
	uvicorn app.main:app --reload

docker:
	docker compose up --build
