#!/bin/bash

# Stop development environment

echo "🛑 Stopping development environment..."

# Stop all containers
docker-compose -f docker-compose.dev.yml down

echo "✅ Development environment stopped!"
