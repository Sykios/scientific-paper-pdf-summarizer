.PHONY: help install test lint format clean docker-build docker-up docker-down run-backend run-frontend run

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	pip install --upgrade pip
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test: ## Run tests
	pytest tests/ -v --cov=backend --cov-report=term --cov-report=html

lint: ## Run linters
	flake8 backend --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 backend --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

format: ## Format code with black
	black backend frontend tests --line-length=100

format-check: ## Check code formatting
	black --check backend frontend tests --line-length=100

clean: ## Clean up generated files
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf build dist

docker-build: ## Build Docker images
	docker-compose build

docker-up: ## Start Docker containers
	docker-compose up -d

docker-down: ## Stop Docker containers
	docker-compose down

docker-logs: ## Show Docker logs
	docker-compose logs -f

run-backend: ## Run backend server
	uvicorn backend.main:app --reload --port 8000

run-frontend: ## Run frontend
	streamlit run frontend/app.py

run: ## Run both backend and frontend (requires tmux)
	tmux new-session -d -s pdf-summarizer 'make run-backend'
	tmux split-window -h -t pdf-summarizer 'sleep 3 && make run-frontend'
	tmux attach -t pdf-summarizer

setup-ollama: ## Pull Ollama model
	@echo "Pulling Ollama model qwen2.5:7b..."
	ollama pull qwen2.5:7b

check-deps: ## Check if dependencies are installed
	@command -v python3 >/dev/null 2>&1 || { echo "Python3 is not installed"; exit 1; }
	@command -v pip >/dev/null 2>&1 || { echo "pip is not installed"; exit 1; }
	@echo "✅ Dependencies OK"
