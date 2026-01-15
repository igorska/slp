# Database Export/Import Scripts

These scripts help you export and import the NHTSA Vehicle Defect Analysis Agent database.

## Export Database

Export the database to a SQL dump file:

```bash
# Basic export (creates timestamped file in ./exports/)
./scripts/export-db.sh

# Export to specific file
./scripts/export-db.sh -f my_backup.sql

# Export to specific directory
./scripts/export-db.sh -d ./backups

# Export without compression
./scripts/export-db.sh --no-compress

# Use different docker-compose file
./scripts/export-db.sh --compose-file docker-compose.prod.yml
```

The export script:
- Creates a SQL dump of the entire database
- Includes schema, data, and indexes
- Handles pgvector extension properly
- Compresses the output by default (gzip)
- Creates timestamped files automatically

**Output format**: Plain SQL dump (`.sql`) or compressed (`.sql.gz`)

## Import Database

Import a database from a SQL dump file:

```bash
# Import from file
./scripts/import-db.sh -f exports/nhtsa_db_20240101_120000.sql

# Import compressed file (automatically detected)
./scripts/import-db.sh -f exports/nhtsa_db_20240101_120000.sql.gz

# Drop existing database before import
./scripts/import-db.sh -f exports/nhtsa_db_20240101_120000.sql --drop-existing

# Use different docker-compose file
./scripts/import-db.sh -f exports/nhtsa_db_20240101_120000.sql --compose-file docker-compose.prod.yml
```

The import script:
- Automatically detects compressed files (.gz)
- Creates the database if it doesn't exist
- Handles pgvector extension
- Verifies the import by checking row counts
- Optionally drops existing database before import

## Prerequisites

1. **Docker and Docker Compose** must be installed
2. **PostgreSQL container** must be running:
   ```bash
   docker compose up -d postgres
   ```

3. **Environment variables** (optional, defaults shown):
   - `POSTGRES_DB=nhtsa_defects`
   - `POSTGRES_USER=postgres`

## Examples

### Full Backup Workflow

```bash
# 1. Export database
./scripts/export-db.sh

# Output: ./exports/nhtsa_db_20240115_143022.sql.gz

# 2. Later, restore from backup
./scripts/import-db.sh -f exports/nhtsa_db_20240115_143022.sql.gz --drop-existing
```

### Transfer Database to Another Server

```bash
# On source server
./scripts/export-db.sh -f transfer.sql

# Copy file to destination server
scp transfer.sql user@destination:/path/to/slp/

# On destination server
./scripts/import-db.sh -f transfer.sql --drop-existing
```

### Scheduled Backups

Add to crontab for daily backups:

```bash
# Edit crontab
crontab -e

# Add this line (runs at 2 AM daily)
0 2 * * * cd /path/to/slp && ./scripts/export-db.sh
```

## File Format

The exported SQL dump includes:
- Database schema (tables, indexes, constraints)
- All data (complaints, vehicles, recalls, etc.)
- Extensions (pgvector, pg_trgm)
- Proper encoding and formatting

The dump is compatible with:
- PostgreSQL 16 (with pgvector extension)
- Standard `psql` import
- Docker container imports
- Cross-platform transfers

## Troubleshooting

### "PostgreSQL container is not running"
```bash
# Start PostgreSQL
docker compose up -d postgres

# Wait for it to be ready
docker compose ps postgres
```

### "Failed to export database"
- Check database credentials in `.env` file
- Verify container is healthy: `docker compose ps`
- Check logs: `docker compose logs postgres`

### "Failed to import database"
- Ensure the dump file is not corrupted
- Check disk space: `df -h`
- Verify database user has proper permissions
- Try importing without `--drop-existing` first

### Large Database Exports

For very large databases:
- Export may take 10-30 minutes
- Compressed files are typically 10-20% of original size
- Monitor disk space during export
- Consider exporting during off-peak hours

## Advanced Usage

### Export Specific Tables Only

Modify the export script or use pg_dump directly:

```bash
docker compose exec postgres pg_dump \
    -U postgres \
    -d nhtsa_defects \
    -t complaints \
    -t vehicles \
    > partial_export.sql
```

### Import with Custom Options

Use psql directly for more control:

```bash
# Decompress first
gunzip -c export.sql.gz > export.sql

# Import with custom settings
docker compose exec -T postgres psql \
    -U postgres \
    -d nhtsa_defects \
    -v ON_ERROR_STOP=1 \
    -f - < export.sql
```

## Security Notes

- Export files contain all database data - keep them secure
- Don't commit export files to version control
- Use strong passwords for database in production
- Consider encrypting backup files for sensitive data
- Set proper file permissions on export files
