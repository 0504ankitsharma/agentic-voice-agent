.PHONY: lint test up

lint:
	ruff check .

test:
	pytest -q

up:
	docker compose up --build
