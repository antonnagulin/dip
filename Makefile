up:
	docker compose up --build

down:
	docker compose down

restart:
	docker compose down
	docker compose up --build

logs:
	docker compose logs -f

backend:
	docker exec -it sport_store_backend bash

db:
	docker exec -it sport_store_db psql -U postgres

migrate:
	docker exec -it sport_store_backend alembic upgrade head

makemigrations:
	docker exec -it sport_store_backend alembic revision --autogenerate -m "update"

install:
	poetry install

run:
	poetry run uvicorn app.main:app --reload

pdfs:
	powershell -ExecutionPolicy Bypass -File scripts/generate_pdfs.ps1

sql:
	docker exec -i sport_store_db psql -U postgres -d sport_store < docs/sql/init_schema_and_seed.sql