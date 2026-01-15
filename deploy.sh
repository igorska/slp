#!/bin/bash

# DigitalOcean Deployment Script for NHTSA Vehicle Defect Analysis Agent
# This script helps automate the deployment process

set -e  # Exit on error

echo "=========================================="
echo "NHTSA Agent Deployment Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${RED}Error: .env file not found!${NC}"
    echo "Please create a .env file with the required environment variables."
    echo "See DEPLOYMENT.md for details."
    exit 1
fi

# Load environment variables
set -a
source .env
set +a

# Check required variables
if [ -z "$OPENAI_API_KEY" ]; then
    echo -e "${RED}Error: OPENAI_API_KEY not set in .env file!${NC}"
    exit 1
fi

if [ -z "$POSTGRES_PASSWORD" ] || [ "$POSTGRES_PASSWORD" = "postgres" ]; then
    echo -e "${YELLOW}Warning: Using default PostgreSQL password. This is insecure for production!${NC}"
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo -e "${GREEN}✓ Environment variables loaded${NC}"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed!${NC}"
    echo "Please install Docker first. See DEPLOYMENT.md for instructions."
    exit 1
fi

# Check if Docker Compose is installed
if ! docker compose version &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed!${NC}"
    echo "Please install Docker Compose first. See DEPLOYMENT.md for instructions."
    exit 1
fi

echo -e "${GREEN}✓ Docker and Docker Compose are installed${NC}"

# Build images
echo ""
echo "Building Docker images..."
docker compose -f docker-compose.prod.yml build

if [ $? -ne 0 ]; then
    echo -e "${RED}Error: Failed to build Docker images${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker images built successfully${NC}"

# Start PostgreSQL and wait for it to be ready
echo ""
echo "Starting PostgreSQL..."
docker compose -f docker-compose.prod.yml up -d postgres

echo "Waiting for PostgreSQL to be ready..."
for i in {1..30}; do
    if docker compose -f docker-compose.prod.yml exec -T postgres pg_isready -U ${POSTGRES_USER:-postgres} &> /dev/null; then
        echo -e "${GREEN}✓ PostgreSQL is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}Error: PostgreSQL failed to start within 30 seconds${NC}"
        docker compose -f docker-compose.prod.yml logs postgres
        exit 1
    fi
    sleep 1
done

# Start API
echo ""
echo "Starting API..."
docker compose -f docker-compose.prod.yml up -d api

# Wait a moment for API to start
sleep 3

# Check API health
echo "Checking API health..."
for i in {1..10}; do
    if curl -f http://localhost:8000/api/health &> /dev/null; then
        echo -e "${GREEN}✓ API is healthy${NC}"
        break
    fi
    if [ $i -eq 10 ]; then
        echo -e "${YELLOW}Warning: API health check failed, but continuing...${NC}"
        docker compose -f docker-compose.prod.yml logs api
    fi
    sleep 2
done

# Ask about data ingestion
echo ""
read -p "Do you want to run data ingestion now? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "Starting data ingestion (this may take a while)..."
    docker compose -f docker-compose.prod.yml run --rm ingestion
    echo -e "${GREEN}✓ Data ingestion completed${NC}"
else
    echo "Skipping data ingestion. You can run it later with:"
    echo "  docker compose -f docker-compose.prod.yml run --rm ingestion"
fi

# Ask about frontend
echo ""
read -p "Do you want to start the frontend? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "Starting frontend..."
    docker compose -f docker-compose.prod.yml up -d frontend
    echo -e "${GREEN}✓ Frontend started${NC}"
    echo ""
    echo "Frontend is available at: http://localhost:3000"
else
    echo "Skipping frontend. You can start it later with:"
    echo "  docker compose -f docker-compose.prod.yml up -d frontend"
fi

# Summary
echo ""
echo "=========================================="
echo -e "${GREEN}Deployment Summary${NC}"
echo "=========================================="
echo ""
echo "Services status:"
docker compose -f docker-compose.prod.yml ps
echo ""
echo "Useful commands:"
echo "  View logs:        docker compose -f docker-compose.prod.yml logs -f"
echo "  Stop services:    docker compose -f docker-compose.prod.yml down"
echo "  Restart services: docker compose -f docker-compose.prod.yml restart"
echo "  Run ingestion:    docker compose -f docker-compose.prod.yml run --rm ingestion"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Set up nginx reverse proxy (see DEPLOYMENT.md)"
echo "2. Configure SSL with Let's Encrypt (see DEPLOYMENT.md)"
echo "3. Set up automatic backups (see DEPLOYMENT.md)"
echo ""
echo -e "${GREEN}Deployment complete!${NC}"
