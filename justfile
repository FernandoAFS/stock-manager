set dotenv-load

CONTAINER_CMD := "podman"
COMPOSE_CMD := "podman compose"
PYTEST_CMD := "uv run python -m pytest -vvs --full-trace"
PG_CONTAINER_NAME := "stock_accounting_postgres_1"

dev:
    uv run uvicorn --reload --reload-dir src src.api.main:app

integration-test \
    $DB_TEST_CONN="postgresql+asyncpg://postgres:postgres@localhost:5432/postgres"\
    : compose-up
    {{PYTEST_CMD}} tests/integration_test

sqlc-gen: gen-schema
	sqlc generate

gen-schema: compose-up
	{{COMPOSE_CMD}} exec postgres sh -c 'pg_dump --schema-only --username=postgres postgres' > sqlc_in/schema.sql

truncate-db: compose-up
    {{COMPOSE_CMD}} exec postgres sh -c 'echo "TRUNCATE TABLE SHARES_DOCUMENTS;" | psql -U postgres -d postgres'

compose-up:
    {{COMPOSE_CMD}} down
    {{COMPOSE_CMD}} up -d
    {{CONTAINER_CMD}} wait --condition=healthy {{PG_CONTAINER_NAME}}
