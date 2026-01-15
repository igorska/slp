#!/bin/bash

# Database Import Script for NHTSA Vehicle Defect Analysis Agent
# Imports a PostgreSQL database from a SQL dump file

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yml}"
DB_NAME="${POSTGRES_DB:-nhtsa_defects}"
DB_USER="${POSTGRES_USER:-postgres}"
DROP_EXISTING="${DROP_EXISTING:-false}"

# Parse command line arguments
INPUT_FILE=""
while [[ $# -gt 0 ]]; do
    case $1 in
        -f|--file)
            INPUT_FILE="$2"
            shift 2
            ;;
        --drop-existing)
            DROP_EXISTING="true"
            shift
            ;;
        --compose-file)
            COMPOSE_FILE="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Import PostgreSQL database from SQL dump file"
            echo ""
            echo "Options:"
            echo "  -f, --file FILE       Input SQL dump file (required)"
            echo "  --drop-existing       Drop existing database before import"
            echo "  --compose-file FILE   Docker Compose file to use (default: docker-compose.yml)"
            echo "  -h, --help            Show this help message"
            echo ""
            echo "Environment variables:"
            echo "  POSTGRES_DB           Database name (default: nhtsa_defects)"
            echo "  POSTGRES_USER         Database user (default: postgres)"
            echo ""
            echo "Examples:"
            echo "  $0 -f exports/nhtsa_db_20240101_120000.sql"
            echo "  $0 -f exports/nhtsa_db_20240101_120000.sql.gz"
            echo "  $0 -f exports/nhtsa_db_20240101_120000.sql --drop-existing"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Check if input file is provided
if [ -z "$INPUT_FILE" ]; then
    echo -e "${RED}Error: Input file is required!${NC}"
    echo "Use -f or --file to specify the SQL dump file"
    echo "Use -h or --help for usage information"
    exit 1
fi

# Check if input file exists
if [ ! -f "$INPUT_FILE" ]; then
    echo -e "${RED}Error: Input file '$INPUT_FILE' not found!${NC}"
    exit 1
fi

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
echo "Database Import"
echo "=========================================="
echo ""
echo "Input file: $INPUT_FILE"
echo "Database: $DB_NAME"
echo "User: $DB_USER"
echo ""

# Check if file is compressed
TEMP_FILE=""
if [[ "$INPUT_FILE" == *.gz ]]; then
    echo "Decompressing file..."
    TEMP_FILE=$(mktemp)
    if ! gunzip -c "$INPUT_FILE" > "$TEMP_FILE"; then
        echo -e "${RED}Error: Failed to decompress file${NC}"
        exit 1
    fi
    INPUT_FILE="$TEMP_FILE"
    echo -e "${GREEN}✓ File decompressed${NC}"
fi

# Warn about dropping existing database
if [ "$DROP_EXISTING" = "true" ]; then
    echo -e "${YELLOW}Warning: This will drop the existing database!${NC}"
    read -p "Are you sure you want to continue? (yes/no) " -r
    echo
    if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
        echo "Import cancelled."
        [ -n "$TEMP_FILE" ] && rm -f "$TEMP_FILE"
        exit 0
    fi
    
    echo "Dropping existing database..."
    docker compose -f "$COMPOSE_FILE" exec -T postgres psql \
        -U "$DB_USER" \
        -d postgres \
        -c "DROP DATABASE IF EXISTS $DB_NAME;" || true
    echo -e "${GREEN}✓ Existing database dropped${NC}"
fi

# Check if database exists
DB_EXISTS=$(docker compose -f "$COMPOSE_FILE" exec -T postgres psql \
    -U "$DB_USER" \
    -d postgres \
    -tAc "SELECT 1 FROM pg_database WHERE datname='$DB_NAME'" 2>/dev/null || echo "")

if [ -z "$DB_EXISTS" ] || [ "$DB_EXISTS" != "1" ]; then
    echo "Creating database..."
    docker compose -f "$COMPOSE_FILE" exec -T postgres psql \
        -U "$DB_USER" \
        -d postgres \
        -c "CREATE DATABASE $DB_NAME;"
    echo -e "${GREEN}✓ Database created${NC}"
fi

# Import database
echo ""
echo "Importing database (this may take a while)..."
echo ""

# Check if the dump file contains CREATE DATABASE statement
if grep -q "CREATE DATABASE" "$INPUT_FILE" 2>/dev/null; then
    # If it contains CREATE DATABASE, we need to connect to postgres database
    # and remove the CREATE DATABASE statement or modify it
    echo "Detected CREATE DATABASE in dump file..."
    
    # Create a temporary file without CREATE DATABASE
    TEMP_DUMP=$(mktemp)
    grep -v "CREATE DATABASE" "$INPUT_FILE" | \
        grep -v "ALTER DATABASE" | \
        sed "s/\\\\connect.*/\\c $DB_NAME/" > "$TEMP_DUMP" || true
    
    if docker compose -f "$COMPOSE_FILE" exec -T postgres psql \
        -U "$DB_USER" \
        -d "$DB_NAME" \
        -f - < "$TEMP_DUMP"; then
        echo -e "${GREEN}✓ Database imported successfully${NC}"
        rm -f "$TEMP_DUMP"
    else
        echo -e "${RED}Error: Failed to import database${NC}"
        rm -f "$TEMP_DUMP"
        [ -n "$TEMP_FILE" ] && rm -f "$TEMP_FILE"
        exit 1
    fi
else
    # Standard import
    if docker compose -f "$COMPOSE_FILE" exec -T postgres psql \
        -U "$DB_USER" \
        -d "$DB_NAME" \
        -f - < "$INPUT_FILE"; then
        echo -e "${GREEN}✓ Database imported successfully${NC}"
    else
        echo -e "${RED}Error: Failed to import database${NC}"
        [ -n "$TEMP_FILE" ] && rm -f "$TEMP_FILE"
        exit 1
    fi
fi

# Clean up temporary file
[ -n "$TEMP_FILE" ] && rm -f "$TEMP_FILE"

# Verify import
echo ""
echo "Verifying import..."
ROW_COUNT=$(docker compose -f "$COMPOSE_FILE" exec -T postgres psql \
    -U "$DB_USER" \
    -d "$DB_NAME" \
    -tAc "SELECT COUNT(*) FROM complaints;" 2>/dev/null || echo "0")

if [ -n "$ROW_COUNT" ] && [ "$ROW_COUNT" != "0" ]; then
    echo -e "${GREEN}✓ Import verified: $ROW_COUNT complaints found${NC}"
else
    echo -e "${YELLOW}Warning: No complaints found in database (database may be empty)${NC}"
fi

echo ""
echo "=========================================="
echo -e "${GREEN}Import Complete!${NC}"
echo "=========================================="
echo ""
echo "Database '$DB_NAME' has been imported successfully."
echo ""
