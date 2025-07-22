
# DRY TO INCLUDE PROFILES ...
CONTAINER_CMD := "podman"
COMPOSE_CMD := "podman compose"
PYTEST_CMD := "uv run python -m pytest -vvs --full-trace"
PG_CONTAINER_NAME := "stock_accounting_postgres_1"

# USED FOR INTEGRATION TESTING
export DB_TEST_CONN := "postgresql+asyncpg://postgres:postgres@localhost:5432/postgres"

sqlc-gen: gen-schema
	sqlc generate

gen-schema: compose-up
	{{COMPOSE_CMD}} exec postgres sh -c 'pg_dump --schema-only --username=postgres postgres' > sqlc_in/schema.sql

integration-test: compose-up
    {{PYTEST_CMD}} tests/integration

truncate-db: compose-up
    {{COMPOSE_CMD}} exec postgres sh -c 'echo "TRUNCATE TABLE TASKS; TRUNCATE TABLE PRE_SUBMIT_TASK;" | psql -U postgres -d postgres'

compose-up:
    {{COMPOSE_CMD}} down
    {{COMPOSE_CMD}} up -d
    {{CONTAINER_CMD}} wait --condition=healthy {{PG_CONTAINER_NAME}}
