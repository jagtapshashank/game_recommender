#!/bin/bash

# Game Recommender Setup Script
# This script automates the initial setup process

set -e  # Exit on error

echo "=================================================="
echo "🎮 Game Recommender System - Setup Script"
echo "=================================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed!"
    echo "Please install Docker Desktop from: https://www.docker.com/products/docker-desktop"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed!"
    echo "Please install Docker Compose"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "⚠️  Please edit .env file and add your credentials:"
        echo "   - TWITCH_CLIENT_ID"
        echo "   - TWITCH_CLIENT_SECRET"
        echo ""
        echo "Get credentials from: https://dev.twitch.tv/"
        echo ""
        read -p "Press Enter after updating .env file..."
    else
        echo "❌ .env.example file not found!"
        exit 1
    fi
else
    echo "✅ .env file already exists"
fi
echo ""

# Verify credentials are set
if grep -q "your_client_id_here" .env || grep -q "your_client_secret_here" .env; then
    echo "⚠️  WARNING: .env file still contains placeholder values!"
    echo "Please update .env with your actual IGDB API credentials"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Build Docker images
echo "🔨 Building Docker images..."
docker-compose build
echo "✅ Docker images built successfully"
echo ""

# Start containers
echo "🚀 Starting containers..."
docker-compose up -d
echo "✅ Containers started"
echo ""

# Wait for MongoDB to be ready
echo "⏳ Waiting for MongoDB to be ready..."
sleep 10

# Check if containers are running
if docker-compose ps | grep -q "Up"; then
    echo "✅ All containers are running!"
else
    echo "❌ Some containers failed to start"
    echo "Check logs with: docker-compose logs"
    exit 1
fi
echo ""

echo "=================================================="
echo "✅ Setup complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Populate the database:"
echo "   docker-compose exec app python -m src.populate_db"
echo "   (This takes 20-40 minutes)"
echo ""
echo "2. View database stats:"
echo "   docker-compose exec app python -m src.populate_db stats"
echo ""
echo "3. Run example queries:"
echo "   docker-compose exec app python -m src.query_examples"
echo ""
echo "4. Access MongoDB:"
echo "   docker-compose exec mongodb mongosh"
echo "   Or use MongoDB Compass: mongodb://localhost:27017"
echo ""
echo "Useful commands:"
echo "  - View logs:    docker-compose logs -f"
echo "  - Stop:         docker-compose down"
echo "  - Restart:      docker-compose restart"
echo ""
echo "Happy gaming! 🎮"
echo "=================================================="