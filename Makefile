.PHONY: setup dev prod down logs backend-test frontend-build migrate

setup:
	cp .env.example .env

dev:
	docker compose up --build

prod:
	docker compose -f docker-compose.prod.yml up --build -d

down:
	docker compose down

logs:
	docker compose logs -f

backend-test:
	cd backend && pytest

frontend-build:
	cd frontend && npm run build

migrate:
	cd backend && alembic upgrade head
