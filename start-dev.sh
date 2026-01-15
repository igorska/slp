#!/bin/bash

# Development startup script
# This starts PostgreSQL and API in Docker with code mounted from your file system

set -e

echo "🚀 Starting development environment..."

# Check if .env file exists
if [ ! -f .env ]; then
  echo "⚠️  Warning: .env file not found. Make sure you have set up your environment variables."
  echo "   You can copy .env.example to .env and add your OPENAI_API_KEY"
fi

# Start all services (PostgreSQL + API with mounted code)
echo "📦 Starting PostgreSQL and API containers..."
docker-compose -f docker-compose.dev.yml up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 3

# Show logs
echo ""
echo "✅ Development environment started!"
echo ""
echo "📝 Services:"
echo "   - PostgreSQL: localhost:5432"
echo "   - API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
echo ""
echo "📂 Your code is mounted - changes will auto-reload!"
echo ""
echo "📋 View logs: docker-compose -f docker-compose.dev.yml logs -f api"
echo "🛑 Stop: ./stop-dev.sh or docker-compose -f docker-compose.dev.yml down"
echo ""

# Follow API logs
docker-compose -f docker-compose.dev.yml logs -f api
