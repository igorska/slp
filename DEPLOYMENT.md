# DigitalOcean Deployment Guide

This guide will help you deploy the NHTSA Vehicle Defect Analysis Agent to a DigitalOcean droplet.

## Quick Start Summary

**Recommended Droplet**: 8GB RAM / 4 vCPUs / 160GB SSD ($48/month)  
**OS**: Ubuntu 22.04 LTS  
**Quick Deploy**: 
1. Create droplet
2. Install Docker: `curl -fsSL https://get.docker.com | sh`
3. Clone repo and run: `./deploy.sh`

For detailed instructions, see below.

## Recommended Droplet Configuration

### Minimum Requirements
- **Size**: 4GB RAM / 2 vCPUs / 80GB SSD ($24/month)
  - Suitable for: Development, testing, low traffic
  - PostgreSQL: ~1.5GB RAM
  - API: ~500MB RAM
  - System: ~500MB RAM
  - Buffer: ~1.5GB RAM

### Recommended for Production
- **Size**: 8GB RAM / 4 vCPUs / 160GB SSD ($48/month)
  - Suitable for: Production workloads, moderate traffic
  - Better performance for vector searches
  - Room for growth
  - Can handle concurrent users

### For High Traffic
- **Size**: 16GB RAM / 8 vCPUs / 320GB SSD ($96/month)
  - Suitable for: High traffic, multiple concurrent users
  - Better for large datasets and complex queries

### Operating System
- **Ubuntu 22.04 LTS** (recommended)
- Alternative: Ubuntu 24.04 LTS

## Step-by-Step Deployment

### 1. Create DigitalOcean Droplet

1. Log in to [DigitalOcean](https://cloud.digitalocean.com)
2. Click **"Create"** → **"Droplets"**
3. Choose:
   - **Image**: Ubuntu 22.04 LTS
   - **Plan**: Regular (choose size based on recommendations above)
   - **Datacenter**: Choose closest to your users
   - **Authentication**: SSH keys (recommended) or root password
4. Click **"Create Droplet"**
5. Wait for droplet to be created (1-2 minutes)
6. Note your droplet's IP address

### 2. Initial Server Setup

Connect to your droplet via SSH:

```bash
ssh root@YOUR_DROPLET_IP
```

#### Update system packages:
```bash
apt update && apt upgrade -y
```

#### Create a non-root user (recommended):
```bash
adduser deploy
usermod -aG sudo deploy
su - deploy
```

#### Install essential tools:
```bash
sudo apt install -y git curl wget
```

### 3. Install Docker and Docker Compose

#### Install Docker:
```bash
# Remove old versions
sudo apt remove docker docker-engine docker.io containerd runc

# Install prerequisites
sudo apt install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Verify installation
docker --version
docker compose version
```

### 4. Configure Firewall

```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

### 5. Clone Your Repository

```bash
# Navigate to home directory
cd ~

# Clone your repository (replace with your repo URL)
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git slp
cd slp

# Or if using SSH:
# git clone git@github.com:YOUR_USERNAME/YOUR_REPO.git slp
```

### 6. Set Up Environment Variables

```bash
# Create .env file
nano .env
```

Add the following content (replace with your actual values):

```env
# Database Configuration
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=nhtsa_defects
POSTGRES_USER=postgres
POSTGRES_PASSWORD=CHANGE_THIS_TO_STRONG_PASSWORD

# OpenAI Configuration (REQUIRED)
OPENAI_API_KEY=your_openai_api_key_here

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
ENVIRONMENT=production

# NHTSA API Configuration
NHTSA_API_BASE_URL=https://api.nhtsa.gov
```

**Important**: 
- Change `POSTGRES_PASSWORD` to a strong password
- Add your actual OpenAI API key
- Save and exit (Ctrl+X, then Y, then Enter)

### 7. Update Docker Compose for Production

Create a production docker-compose file:

```bash
cp docker-compose.yml docker-compose.prod.yml
nano docker-compose.prod.yml
```

Update the frontend service to use your domain:

```yaml
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: nhtsa_frontend
    ports:
      - "80:80"
    depends_on:
      - api
    environment:
      - VITE_API_BASE_URL=http://YOUR_DOMAIN_OR_IP:8000
    # Remove profiles so it runs by default
```

Or better yet, use nginx as a reverse proxy (see step 10).

### 8. Build and Start Services

```bash
# Build images
docker compose -f docker-compose.prod.yml build

# Start services (without ingestion)
docker compose -f docker-compose.prod.yml up -d postgres api

# Wait for PostgreSQL to be ready (30-60 seconds)
docker compose -f docker-compose.prod.yml logs -f postgres
# Press Ctrl+C when you see "database system is ready to accept connections"
```

### 9. Run Data Ingestion

```bash
# Run ingestion (this may take a while)
docker compose -f docker-compose.prod.yml run --rm ingestion

# Or run with a limit for testing:
# docker compose -f docker-compose.prod.yml run --rm ingestion python -m ingestion.main --limit 10000
```

**Note**: Full ingestion can take 30-60 minutes depending on data size and droplet performance.

### 10. Set Up Nginx Reverse Proxy (Recommended)

This provides SSL, better security, and routes traffic properly.

#### Install Nginx:
```bash
sudo apt install -y nginx
```

#### Create Nginx configuration:
```bash
sudo nano /etc/nginx/sites-available/nhtsa
```

Add the following (replace `YOUR_DOMAIN` with your domain or IP):

```nginx
# Upstream for API
upstream api_backend {
    server localhost:8000;
}

# Upstream for frontend
upstream frontend_backend {
    server localhost:3000;
}

# Redirect HTTP to HTTPS (if using SSL)
server {
    listen 80;
    server_name YOUR_DOMAIN;

    # For Let's Encrypt verification
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }

    # Redirect to HTTPS (uncomment after SSL setup)
    # return 301 https://$server_name$request_uri;
    
    # Temporary: serve directly (remove after SSL setup)
    location / {
        proxy_pass http://frontend_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api {
        proxy_pass http://api_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # SSE support
        proxy_buffering off;
        proxy_cache off;
        chunked_transfer_encoding off;
        proxy_read_timeout 300s;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/nhtsa /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl restart nginx
```

Update docker-compose.prod.yml to expose frontend on port 3000:
```yaml
  frontend:
    ports:
      - "3000:80"
```

Restart services:
```bash
docker compose -f docker-compose.prod.yml up -d
```

### 11. Set Up SSL with Let's Encrypt (Recommended)

If you have a domain name:

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d YOUR_DOMAIN

# Certbot will automatically configure nginx
# Follow the prompts

# Test auto-renewal
sudo certbot renew --dry-run
```

Certificates auto-renew every 90 days.

### 12. Update Frontend API URL

If using a domain, update the frontend to use HTTPS:

```bash
# Update docker-compose.prod.yml
nano docker-compose.prod.yml
```

Change:
```yaml
  frontend:
    environment:
      - VITE_API_BASE_URL=https://YOUR_DOMAIN/api
```

Rebuild frontend:
```bash
docker compose -f docker-compose.prod.yml build frontend
docker compose -f docker-compose.prod.yml up -d frontend
```

### 13. Verify Deployment

1. **Check services are running**:
```bash
docker compose -f docker-compose.prod.yml ps
```

2. **Check logs**:
```bash
docker compose -f docker-compose.prod.yml logs -f
```

3. **Test API health**:
```bash
curl http://YOUR_DOMAIN_OR_IP/api/health
```

4. **Test frontend**:
   - Open browser: `http://YOUR_DOMAIN_OR_IP` (or `https://YOUR_DOMAIN` if SSL is set up)
   - You should see the chat interface

### 14. Set Up Automatic Backups (Important!)

#### Using the Export Script (Recommended):

The project includes a database export script that handles everything automatically:

```bash
# Export database (creates timestamped file in ./exports/)
cd ~/slp
./scripts/export-db.sh

# Or export to specific location
./scripts/export-db.sh -f ~/backups/nhtsa_backup.sql
```

#### Manual Backup Script (Alternative):

If you prefer a custom backup script:

```bash
mkdir -p ~/backups
nano ~/backup-db.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR=~/backups
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/nhtsa_db_$DATE.sql"

cd ~/slp
docker compose -f docker-compose.prod.yml exec -T postgres pg_dump -U postgres nhtsa_defects > "$BACKUP_FILE"

# Compress
gzip "$BACKUP_FILE"

# Keep only last 7 days
find "$BACKUP_DIR" -name "nhtsa_db_*.sql.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_FILE.gz"
```

Make executable:
```bash
chmod +x ~/backup-db.sh
```

#### Add to Crontab (daily at 2 AM):
```bash
crontab -e
```

Add:
```
0 2 * * * /home/deploy/backup-db.sh >> /home/deploy/backup.log 2>&1
```

#### Restore from Backup:

To restore a database backup:

```bash
# Import from backup file
cd ~/slp
./scripts/import-db.sh -f ~/backups/nhtsa_db_20240115_020000.sql.gz --drop-existing
```

See `scripts/README.md` for more details on export/import options.

### 15. Monitoring and Maintenance

#### View logs:
```bash
# All services
docker compose -f docker-compose.prod.yml logs -f

# Specific service
docker compose -f docker-compose.prod.yml logs -f api
```

#### Restart services:
```bash
docker compose -f docker-compose.prod.yml restart
```

#### Update application:
```bash
cd ~/slp
git pull
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d
```

#### Check disk space:
```bash
df -h
docker system df
```

#### Clean up unused Docker resources:
```bash
docker system prune -a --volumes
```

## Troubleshooting

### Services won't start
```bash
# Check logs
docker compose -f docker-compose.prod.yml logs

# Check if ports are in use
sudo netstat -tulpn | grep -E ':(80|443|8000|3000|5432)'
```

### Database connection errors
```bash
# Check PostgreSQL is running
docker compose -f docker-compose.prod.yml ps postgres

# Check database logs
docker compose -f docker-compose.prod.yml logs postgres

# Test connection
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -d nhtsa_defects -c "SELECT 1;"
```

### Frontend can't connect to API
- Check `VITE_API_BASE_URL` in docker-compose.prod.yml
- Check nginx configuration
- Check firewall rules
- Verify API is running: `curl http://localhost:8000/api/health`

### Out of memory
- Check memory usage: `free -h`
- Check Docker stats: `docker stats`
- Consider upgrading droplet size
- Reduce PostgreSQL shared_buffers if needed

## Security Checklist

- [ ] Changed default PostgreSQL password
- [ ] Set up firewall (UFW)
- [ ] Using SSH keys (not passwords)
- [ ] Set up SSL/HTTPS
- [ ] Updated CORS settings in production
- [ ] Secured .env file (not in git)
- [ ] Set up regular backups
- [ ] Limited SSH access (optional: change SSH port)
- [ ] Set up monitoring/alerting (optional)

## Cost Optimization

1. **Use smaller droplet for development/testing**
2. **Enable DigitalOcean snapshots** for backups (cheaper than keeping old backups)
3. **Use DigitalOcean Spaces** for off-droplet backups (optional)
4. **Monitor resource usage** and scale down if possible
5. **Set up alerts** for high usage

## Next Steps

1. Set up a domain name (if not already done)
2. Configure DNS to point to your droplet IP
3. Set up monitoring (e.g., UptimeRobot, Pingdom)
4. Configure log aggregation (optional)
5. Set up CI/CD for automated deployments (optional)

## Support

For issues or questions:
- Check application logs: `docker compose -f docker-compose.prod.yml logs`
- Check system logs: `journalctl -u nginx` or `journalctl -u docker`
- Review DigitalOcean documentation: https://docs.digitalocean.com
