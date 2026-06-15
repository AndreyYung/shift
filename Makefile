.PHONY: install run test lint docker-build docker-up docker-down

install:
	poetry install --with dev

run:
	poetry run uvicorn app.main:app --reload

test:
	poetry run pytest -v

test-cov:
	poetry run pytest --cov=app --cov-report=term-missing

docker-build:
	docker build -t booking-service .

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down -v
