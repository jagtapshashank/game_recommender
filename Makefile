.PHONY: help setup build up down restart logs shell mongo populate stats query clean

# Default target
help:
	@echo "=================================================="
	@echo "🎮 Game Recommender System - Make Commands"
	@echo "=================================================="
	@echo ""
	@echo "Setup & Build:"
	@echo "  make setup       - Run complete setup (recommended for first time)"
	@echo "  make build       - Build Docker images"
	@echo ""
	@echo "Container Management:"
	@echo "  make up          - Start all containers"
	@echo "  make down        - Stop all containers"
	@echo "  make restart     - Restart all containers"
	@echo "  make logs        - View logs"
	@echo ""
	@echo "Database Operations:"
	@echo "  make populate    - Populate database with IGDB games (20-40 min)"
	@echo "  make stats       - Show database statistics"
	@echo "  make query       - Run example queries"
	@echo ""
	@echo "Access:"
	@echo "  make shell       - Access app container shell"
	@echo "  make mongo       - Access MongoDB shell"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean       - Stop containers and remove volumes (deletes data!)"
	@echo ""
	@echo "=================================================="

# Complete setup
setup:
	@echo "🚀 Running setup..."
	@if [ ! -f .env ]; then \
		echo "📝 Creating .env file..."; \
		cp .env.example .env; \
		echo "⚠️  Please edit .env and add your IGDB credentials"; \
		exit 1; \
	fi
	@echo "🔨 Building images..."
	docker-compose build
	@echo "▶️  Starting containers..."
	docker-compose up -d
	@echo "⏳ Waiting for MongoDB..."
	@sleep 10
	@echo "✅ Setup complete!"
	@echo ""
	@echo "Next: Run 'make populate' to fetch games from IGDB"

# Build images
build:
	docker-compose build

# Start containers
up:
	docker-compose up -d
	@echo "✅ Containers started"
	@echo "Run 'make logs' to view logs"

# Stop containers
down:
	docker-compose down
	@echo "✅ Containers stopped"

# Restart containers
restart:
	docker-compose restart
	@echo "✅ Containers restarted"

# View logs
logs:
	docker-compose logs -f

# Access app shell
shell:
	docker-compose exec app bash

# Access MongoDB shell
mongo:
	docker-compose exec mongodb mongosh game_recommender

# Populate database
populate:
	@echo "📊 Starting database population..."
	@echo "⏱️  This will take 20-40 minutes"
	@echo "Press Ctrl+C to cancel"
	@sleep 3
	docker-compose exec app python -m src.populate_db

# Show database stats
stats:
	docker-compose exec app python -m src.populate_db stats

# Run example queries
query:
	docker-compose exec app python -m src.query_examples

# Clean everything (including data!)
clean:
	@echo "⚠️  WARNING: This will delete all data!"
	@read -p "Are you sure? (y/N): " -n 1 -r; \
	echo ""; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		echo "✅ Cleaned up"; \
	else \
		echo "❌ Cancelled"; \
	fi

# Run chat interface
chat:
	docker-compose exec app python -m src.chat_loop

# Test IGDB connection
test:
	docker-compose exec app python src/test_igdb.py

# Check container status
status:
	docker-compose ps