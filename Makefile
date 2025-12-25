.PHONY: help up down logs api-shell worker-shell seed demo test fmt lint

help:
	@echo "Targets:"
	@echo "  up        - start all services"
	@echo "  down      - stop services"
	@echo "  logs      - tail logs"
	@echo "  seed      - seed demo cases"
	@echo "  demo      - generate demo evidence zips (datasets/)"
	@echo "  test      - run backend tests"
	@echo "  fmt       - format python"
	@echo "  lint      - lint python"

up:
	docker compose up --build

down:
	docker compose down -v

logs:
	docker compose logs -f --tail=200

demo:
	python scripts/generate_demo_cases.py

seed:
	docker compose run --rm api python /app/scripts/seed_demo_cases.py

test:
	docker compose run --rm api pytest -q

fmt:
	docker compose run --rm api ruff format .
	docker compose run --rm api ruff check . --fix

lint:
	docker compose run --rm api ruff check .
