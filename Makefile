.PHONY: help build up down restart logs clean dev dev-down test shell db-shell migrate backup

# Default target
help:
	@echo "HyperYield Docker Commands"
	@echo "=========================="
	@echo "Production:"
	@echo "  make build          - Build all Docker images"
	@echo "  make up             - Start all services"
	@echo "  make down           - Stop all services"
	@echo "  make restart        - Restart all services"
	@echo "  make logs           - View logs (all services)"
	@echo "  make logs-backend   - View backend logs"
	@echo "  make logs-frontend  - View frontend logs"
	@echo ""
	@echo "Development:"
	@echo "  make dev            - Start development environment"
	@echo "  make dev-down       - Stop development environment"
	@echo "  make dev-logs       - View development logs"
	@echo ""
	@echo "Database:"
	@echo "  make db-shell       - Access PostgreSQL shell"
	@echo "  make migrate        - Run database migrations"
	@echo "  make backup         - Backup database"
	@echo ""
	@echo "Utilities:"
	@echo "  make shell          - Open backend shell"
	@echo "  make test           - Run tests"
	@echo "  make clean          - Remove containers and volumes"
	@echo "  make prune          - Clean up Docker system"

# Production commands
check:
	@./scripts/pre-docker-check.sh

build:
	@echo "Building production images..."
	docker-compose build

up: check
	@echo "Starting production services..."
	docker-compose up -d
	@echo "Services started!"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

down:
	@echo "Stopping production services..."
	docker-compose down

restart:
	@echo "Restarting all services..."
	docker-compose restart

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

# Development commands
dev:
	@echo "Starting development environment..."
	docker-compose -f docker-compose.dev.yml up -d
	@echo "Development services started!"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend: http://localhost:8000"
	@echo "pgAdmin: http://localhost:5050"
	@echo "Redis Commander: http://localhost:8081"

dev-down:
	@echo "Stopping development services..."
	docker-compose -f docker-compose.dev.yml down

dev-logs:
	docker-compose -f docker-compose.dev.yml logs -f

# Database commands
db-shell:
	@echo "Opening PostgreSQL shell..."
	docker-compose exec postgres psql -U hyperyield -d hyperyield

migrate:
	@echo "Running database migrations..."
	docker-compose exec backend alembic upgrade head

backup:
	@echo "Backing up database..."
	@mkdir -p backups
	docker-compose exec -T postgres pg_dump -U hyperyield hyperyield > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup complete!"

# Utility commands
shell:
	@echo "Opening backend shell..."
	docker-compose exec backend bash

test:
	@echo "Running tests..."
	docker-compose exec backend pytest

clean:
	@echo "Removing containers and volumes..."
	docker-compose down -v
	@echo "Cleanup complete!"

prune:
	@echo "Cleaning up Docker system..."
	docker system prune -a --volumes
	@echo "Docker cleanup complete!"

# Status check
status:
	@echo "Service Status:"
	@docker-compose ps

health:
	@echo "Health Checks:"
	@echo "Backend:"
	@curl -s http://localhost:8000/health || echo "Backend not responding"
	@echo "\nFrontend:"
	@curl -s http://localhost:3000 > /dev/null && echo "Frontend OK" || echo "Frontend not responding"
