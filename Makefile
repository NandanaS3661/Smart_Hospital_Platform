.PHONY: up down logs test seed
up:
	docker compose up --build
down:
	docker compose down
logs:
	docker compose logs -f
seed:
	docker compose exec backend python -m app.seed
test:
	cd backend && pytest
