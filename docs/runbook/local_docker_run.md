# Local Docker Runbook

This runbook documents the verified local Docker workflow for running the Financial Draft System with PostgreSQL.

## Current stack

- App: FastAPI / Uvicorn
- Database: PostgreSQL 16 Alpine
- Runtime: Docker Compose
- Local app URL: http://127.0.0.1:8000

## Start PostgreSQL

docker compose up -d postgres
docker compose ps

PostgreSQL should show:

postgres healthy

## Build the app image

docker compose build app

## Apply database migrations

docker compose run --rm app python -m alembic upgrade head

## Verify Alembic state

docker compose run --rm app python -m alembic current
docker compose run --rm app python -m alembic heads

Expected head:

012_fix_tech_logs_schema (head)

## Start the app

docker compose up -d app
docker compose ps

The app should show:

app healthy

## Verify the home page

curl.exe http://127.0.0.1:8000

A valid HTML response confirms that the app is responding.

## Manual smoke test pages

Open these pages in the browser:

http://127.0.0.1:8000/
http://127.0.0.1:8000/auth/login
http://127.0.0.1:8000/clients/
http://127.0.0.1:8000/files/
http://127.0.0.1:8000/admin/access-control
http://127.0.0.1:8000/admin/technical

Expected result:

Home page: OK
Login: OK
Clients: OK
Files: OK
Access control: OK
Technical console: OK

## Run tests

docker compose run --rm `
  -e APP_ENV=testing `
  -e DATABASE_URL=postgresql://fds_user:fds_password@postgres:5432/fds_migration_test `
  -v "H:\GitHub\financial system\tests:/app/tests:ro" `
  app python -m pytest tests

Current verified result:

79 passed, 7 warnings

The warnings are existing deprecation warnings from FastAPI and pydyf and do not block local operation.

## Useful logs

docker compose logs app --tail=200
docker compose logs postgres --tail=100

## Stop services

docker compose stop app
docker compose stop postgres
