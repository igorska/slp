#!/bin/bash

# Database Export Script for NHTSA Vehicle Defect Analysis Agent
# Exports the PostgreSQL database to a SQL dump file

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
OUTPUT_DIR="${OUTPUT_DIR:-./exports}"
DB_NAME="${POSTGRES_DB:-nhtsa_defects}"
DB_USER="${POSTGRES_USER:-postgres}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
OUTPUT_FILE="${OUTPUT_FILE:-${OUTPUT_DIR}/nhtsa_db_${TIMESTAMP}.sql}"
COMPRESS="${COMPRESS:-true}"

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -f|--file)
            OUTPUT_FILE="$2"
            shift 2
            ;;
        -d|--dir)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        --no-compress)
            COMPRESS="false"
            shift
            ;;
        --compose-file)
            COMPOSE_FILE="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Export PostgreSQL database to SQL dump file"
            echo ""
            echo "Options:"
            echo "  -f, --file FILE       Output file path (default: ./exports/nhtsa_db_TIMESTAMP.sql)"
            echo "  -d, --dir DIR         Output directory (default: ./exports)"
            echo "  --no-compress         Don't compress the output file"
            echo "  --compose-file FILE   Docker Compose file to use (default: docker-compose.yml)"
            echo "  -h, --help            Show this help message"
            echo ""
            echo "Environment variables:"
            echo "  POSTGRES_DB           Database name (default: nhtsa_defects)"
            echo "  POSTGRES_USER         Database user (default: postgres)"
            echo ""
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Create output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

# Check if Docker Compose file exists
if [ ! -f "$COMPOSE_FILE" ]; then
    echo -e "${RED}Error: Docker Compose file '$COMPOSE_FILE' not found!${NC}"
    exit 1
fi

# Check if PostgreSQL container is running
if ! docker compose -f "$COMPOSE_FILE" ps postgres | grep -q "Up"; then
    echo -e "${RED}Error: PostgreSQL container is not running!${NC}"
    echo "Start it with: docker compose -f $COMPOSE_FILE up -d postgres"
    exit 1
fi

echo "=========================================="
echo "Database Export"
echo "=========================================="
echo ""
echo "Database: $DB_NAME"
echo "User: $DB_USER"
echo "Output: $OUTPUT_FILE"
echo ""

# Export database
echo "Exporting database..."
if docker compose -f "$COMPOSE_FILE" exec -T postgres pg_dump \
    -U "$DB_USER" \
    -d "$DB_NAME" \
    --clean \
    --if-exists \
    --create \
    --format=plain \
    --no-owner \
    --no-acl \
    > "$OUTPUT_FILE"; then
    echo -e "${GREEN}✓ Database exported successfully${NC}"
else
    echo -e "${RED}Error: Failed to export database${NC}"
    exit 1
fi

# Get file size
FILE_SIZE=$(du -h "$OUTPUT_FILE" | cut -f1)
echo "File size: $FILE_SIZE"

# Compress if requested
if [ "$COMPRESS" = "true" ]; then
    echo ""
    echo "Compressing file..."
    if gzip -f "$OUTPUT_FILE"; then
        OUTPUT_FILE="${OUTPUT_FILE}.gz"
        COMPRESSED_SIZE=$(du -h "$OUTPUT_FILE" | cut -f1)
        echo -e "${GREEN}✓ File compressed successfully${NC}"
        echo "Compressed size: $COMPRESSED_SIZE"
    else
        echo -e "${YELLOW}Warning: Failed to compress file (continuing anyway)${NC}"
    fi
fi

echo ""
echo "=========================================="
echo -e "${GREEN}Export Complete!${NC}"
echo "=========================================="
echo ""
echo "Export file: $OUTPUT_FILE"
echo ""
echo "To import this database, use:"
echo "  ./scripts/import-db.sh -f $OUTPUT_FILE"
echo ""
