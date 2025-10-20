# EVIA Project Makefile
# Easy commands for development and deployment

.PHONY: help build up down logs clean dev prod test

# Default target
help:
	@echo "EVIA Project Management"
	@echo "======================"
	@echo ""
	@echo "Development Commands:"
	@echo "  make dev          - Start development environment"
	@echo "  make dev-build    - Build development images"
	@echo "  make dev-logs     - View development logs"
	@echo "  make dev-down     - Stop development environment"
	@echo ""
	@echo "Production Commands:"
	@echo "  make prod         - Start production environment"
	@echo "  make prod-build   - Build production images"
	@echo "  make prod-logs    - View production logs"
	@echo "  make prod-down    - Stop production environment"
	@echo ""
	@echo "Database Commands:"
	@echo "  make db-migrate   - Run database migrations"
	@echo "  make db-reset     - Reset database (WARNING: destroys data)"
	@echo ""
	@echo "Utility Commands:"
	@echo "  make clean        - Clean up containers and volumes"
	@echo "  make logs         - View all logs"
	@echo "  make test         - Run tests"
	@echo "  make setup        - Initial project setup"

# Development environment
dev:
	@echo "🚀 Starting development environment..."
	docker-compose -f docker-compose.dev.yml up -d

dev-build:
	@echo "🔨 Building development images..."
	docker-compose -f docker-compose.dev.yml build

dev-logs:
	@echo "📋 Viewing development logs..."
	docker-compose -f docker-compose.dev.yml logs -f

dev-down:
	@echo "🛑 Stopping development environment..."
	docker-compose -f docker-compose.dev.yml down

# Production environment
prod:
	@echo "🚀 Starting production environment..."
	docker-compose -f docker-compose.prod.yml up -d

prod-build:
	@echo "🔨 Building production images..."
	docker-compose -f docker-compose.prod.yml build

prod-logs:
	@echo "📋 Viewing production logs..."
	docker-compose -f docker-compose.prod.yml logs -f

prod-down:
	@echo "🛑 Stopping production environment..."
	docker-compose -f docker-compose.prod.yml down

# Database operations
db-migrate:
	@echo "🗄️ Running database migrations..."
	docker-compose -f docker-compose.dev.yml exec backend alembic upgrade head

db-reset:
	@echo "⚠️  Resetting database (this will destroy all data)..."
	@read -p "Are you sure? (y/N): " confirm && [ "$$confirm" = "y" ]
	docker-compose -f docker-compose.dev.yml down -v
	docker-compose -f docker-compose.dev.yml up -d postgres
	sleep 10
	docker-compose -f docker-compose.dev.yml exec postgres psql -U flamurmaliqi -d evia_local -f /docker-entrypoint-initdb.d/init-db.sql

# Utility commands
clean:
	@echo "🧹 Cleaning up containers and volumes..."
	docker-compose -f docker-compose.dev.yml down -v --remove-orphans
	docker-compose -f docker-compose.prod.yml down -v --remove-orphans
	docker system prune -f

logs:
	@echo "📋 Viewing all logs..."
	docker-compose logs -f

test:
	@echo "🧪 Running tests..."
	docker-compose -f docker-compose.dev.yml exec backend pytest
	docker-compose -f docker-compose.dev.yml exec frontend npm test

setup:
	@echo "⚙️  Setting up EVIA project..."
	@echo "1. Copying environment files..."
	cp env.example .env
	@echo "2. Creating necessary directories..."
	mkdir -p nginx/ssl
	@echo "3. Setting up local development..."
	./setup-local.sh
	@echo "✅ Setup complete! Run 'make dev' to start development environment."

# Quick start for new developers
quickstart: setup dev
	@echo "🎉 EVIA is ready! Visit http://localhost:8080"
