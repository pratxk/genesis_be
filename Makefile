# Genesis backend — common tasks (uv-based). Run `make` to see all targets.
.DEFAULT_GOAL := help
.PHONY: help install dev run test lock fmt lint health \
        docker-build docker-up docker-down docker-logs db-setup

PORT ?= 7860
API ?= http://localhost:$(PORT)

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## Create .venv and install runtime deps (uv sync)
	uv sync

dev: ## Run the API locally with autoreload
	uv run uvicorn app.main:app --host 0.0.0.0 --port $(PORT) --reload

run: ## Run the API locally (no reload)
	uv run uvicorn app.main:app --host 0.0.0.0 --port $(PORT)

test: ## Run the test suite
	uv run --with pytest --with httpx pytest -v

lock: ## Resolve and write uv.lock (commit it for reproducible builds)
	uv lock

fmt: ## Format code with ruff
	uvx ruff format app tests

lint: ## Lint code with ruff
	uvx ruff check app tests

health: ## Curl the running API's /health endpoint
	curl -fsS $(API)/health && echo

db-setup: ## Reminder: how to apply the DB schema
	@echo "Paste setup.sql into the Supabase SQL editor (Dashboard -> SQL Editor)."

docker-build: ## Build the Docker image
	docker compose build

docker-up: ## Start API + local Qdrant via docker compose
	docker compose up --build

docker-down: ## Stop and remove the compose stack
	docker compose down

docker-logs: ## Tail the API container logs
	docker compose logs -f api
