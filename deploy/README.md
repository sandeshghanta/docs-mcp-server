# Deployment Guide

Deploy both documentation MCP servers using Docker Compose.

## Quick Start

```bash
# Start both servers
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop servers
docker-compose down
```

That's it! The servers are now running:
- **Scraper:** http://localhost:6281
- **Reader:** http://localhost:6282

## Prerequisites

- Docker Engine 20.10+
- Docker Compose v2.0+
- Sufficient disk space for database (~100MB per 1000 documents)

**Check versions:**
```bash
docker --version
docker-compose --version
```

## Configuration

### Using Default Settings

The docker-compose.yml comes with sensible defaults. Just run:

```bash
docker-compose up -d
```

### Custom Configuration

1. **Copy environment template:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` with your settings:**
   ```bash
   # Example customizations
   SCRAPER_MAX_DEPTH=5
   SCRAPER_MAX_PAGES=200
   REGISTRY=ghcr.io/myorg
   ```

3. **Start with custom config:**
   ```bash
   docker-compose up -d
   ```

### Configuration Options

See [.env.example](.env.example) for all available options:
- Scraper limits (depth, pages, delay)
- Network settings
- Database paths
- Logging levels

## Service Management

### Starting Services

```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d scraper
docker-compose up -d reader

# Start in foreground (see logs)
docker-compose up

# Start with rebuild
docker-compose up -d --build
```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop specific service
docker-compose stop scraper
docker-compose stop reader

# Stop and remove volumes (⚠️ deletes database)
docker-compose down -v
```

### Restarting Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart reader
```

### Viewing Status

```bash
# Show running containers
docker-compose ps

# Show resource usage
docker stats docs-scraper-mcp docs-reader-mcp
```

## Viewing Logs

```bash
# All services, follow mode
docker-compose logs -f

# Specific service
docker-compose logs -f scraper
docker-compose logs -f reader

# Last 100 lines
docker-compose logs --tail=100 reader

# Since timestamp
docker-compose logs --since 2024-01-01T00:00:00
```

## Architecture

### Network Topology

```
┌─────────────────────────────────┐
│  Scraper (port 6281)            │
│  - Default bridge network       │
│  - Internet access: ✓           │
│  - Can crawl external sites     │
└────────────┬────────────────────┘
             │
         docs-data volume
             │
┌────────────┴────────────────────┐
│  Reader (port 6282)             │
│  - Isolated network             │
│  - Internet access: ✗           │
│  - Security: Network isolated   │
└─────────────────────────────────┘
```

### Network Security

The **reader server is network-isolated** for security:
- Cannot access internet
- Cannot make outbound connections
- DNS disabled
- Network capabilities dropped

This prevents:
- Data exfiltration
- Outbound attacks
- DNS-based attacks

**Testing isolation:**
```bash
# This should FAIL (timeout)
docker exec docs-reader-mcp curl -m 5 https://google.com

# This should SUCCEED
docker exec docs-scraper-mcp curl -m 5 https://google.com
```

### Data Persistence

Both servers share a **Docker volume**:

```bash
# Volume name
docs-data

# Inspect volume
docker volume inspect deploy_docs-data

# Backup database
docker run --rm -v deploy_docs-data:/data -v $(pwd):/backup alpine \
    tar czf /backup/docs-backup.tar.gz -C /data .

# Restore database
docker run --rm -v deploy_docs-data:/data -v $(pwd):/backup alpine \
    tar xzf /backup/docs-backup.tar.gz -C /data
```

## Using the Servers

### Scraping Documentation

**Via MCP (in Claude):**

Configure Claude Desktop (see [MCP Client Configuration](#mcp-client-configuration) below), then use:

```
scrape_documentation(
    start_url="https://react.dev",
    library="react",
    version="19.0",
    max_depth=2,
    max_pages=50
)
```

**Via CLI (future enhancement):**

```bash
docker exec docs-scraper-mcp python scraper/cli.py scrape \
    --url https://react.dev \
    --library react \
    --version 19.0
```

### Searching Documentation

**Via MCP (in Claude):**

```
search_documentation(
    query_text="hooks lifecycle",
    library="react",
    limit=10
)

list_libraries()

browse_library(library="react", version="19.0")
```

## MCP Client Configuration

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "docs-scraper": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "docs-scraper-mcp",
        "python",
        "scraper/server.py"
      ]
    },
    "docs-reader": {
      "command": "docker",
      "args": [
        "exec",
        "-i",
        "docs-reader-mcp",
        "python",
        "reader/server.py"
      ]
    }
  }
}
```

**Note:** Containers must be running before starting Claude Desktop.

### Other MCP Clients

For clients that support HTTP MCP endpoints (if you expose them):

- Scraper: `http://localhost:6281`
- Reader: `http://localhost:6282`

## Troubleshooting

### Services Won't Start

**Check Docker is running:**
```bash
docker ps
```

**Check logs for errors:**
```bash
docker-compose logs
```

**Common issues:**
- Port already in use: Change ports in docker-compose.yml
- Permission denied: Check Docker daemon permissions
- Image not found: Run `cd ../docker && ./build.sh`

### Cannot Access Servers

**Check services are running:**
```bash
docker-compose ps
```

**Check ports are exposed:**
```bash
netstat -an | grep -E '6281|6282'
```

**Test connectivity:**
```bash
curl http://localhost:6281
curl http://localhost:6282
```

### Reader Cannot Access Internet (Expected)

This is **intentional** for security. Reader is network-isolated.

**Verify isolation:**
```bash
# Should fail
docker exec docs-reader-mcp ping -c 1 8.8.8.8

# Should succeed
docker exec docs-scraper-mcp ping -c 1 8.8.8.8
```

### Scraper Cannot Access Internet (Problem)

**Check DNS resolution:**
```bash
docker exec docs-scraper-mcp nslookup google.com
```

**Check network:**
```bash
docker network inspect bridge
```

**Restart scraper:**
```bash
docker-compose restart scraper
```

### Database Issues

**Check database file:**
```bash
docker exec docs-reader-mcp ls -lh /data/
```

**Check database size:**
```bash
docker volume inspect deploy_docs-data | grep Mountpoint
sudo du -sh /var/lib/docker/volumes/deploy_docs-data/_data/
```

**Reset database (⚠️ deletes all data):**
```bash
docker-compose down -v
docker-compose up -d
```

### Container Keeps Restarting

**Check logs:**
```bash
docker-compose logs --tail=50 scraper
```

**Common causes:**
- Database corruption
- Port conflict
- Missing dependencies (shouldn't happen with Docker)
- Configuration error

**Disable auto-restart temporarily:**
```yaml
# In docker-compose.yml, change:
restart: unless-stopped
# To:
restart: "no"
```

## Maintenance

### Updating Images

```bash
# Pull latest images
docker-compose pull

# Restart with new images
docker-compose up -d
```

### Cleaning Up

```bash
# Remove stopped containers
docker-compose down

# Remove unused images
docker image prune

# Remove unused volumes (⚠️ careful)
docker volume prune

# Complete cleanup (⚠️ deletes everything)
docker-compose down -v
docker image rm docs-scraper-mcp:latest docs-reader-mcp:latest
```

### Monitoring

**Resource usage:**
```bash
docker stats docs-scraper-mcp docs-reader-mcp
```

**Health checks:**
```bash
docker inspect docs-reader-mcp | grep -A 10 Health
```

**Disk usage:**
```bash
docker system df
```

## Production Deployment

### Using Registry Images

1. **Build and push images:**
   ```bash
   cd ../docker
   export REGISTRY=ghcr.io/yourusername
   ./build.sh
   ./push.sh
   ```

2. **Update docker-compose.yml with SHA pins:**
   ```yaml
   services:
     scraper:
       image: ghcr.io/yourusername/docs-scraper-mcp@sha256:abc123...
     reader:
       image: ghcr.io/yourusername/docs-reader-mcp@sha256:def456...
   ```

3. **Deploy on production server:**
   ```bash
   docker-compose pull
   docker-compose up -d
   ```

### Security Best Practices

- ✅ Use SHA-pinned images
- ✅ Keep reader network-isolated
- ✅ Run containers as non-root user (already configured)
- ✅ Regularly update base images
- ✅ Monitor container logs
- ✅ Backup database regularly
- ✅ Use secrets for sensitive config (if needed)
- ✅ Enable Docker Content Trust

### Backup Strategy

**Automated backup script:**
```bash
#!/bin/bash
# backup-docs-db.sh

BACKUP_DIR="/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

docker run --rm \
  -v deploy_docs-data:/data:ro \
  -v "$BACKUP_DIR":/backup \
  alpine \
  tar czf "/backup/docs-db-$TIMESTAMP.tar.gz" -C /data .

# Keep only last 7 days
find "$BACKUP_DIR" -name "docs-db-*.tar.gz" -mtime +7 -delete
```

**Run daily via cron:**
```bash
0 2 * * * /path/to/backup-docs-db.sh
```

### Monitoring Setup

**Health check endpoint (future):**
- Scraper: `http://localhost:6281/health`
- Reader: `http://localhost:6282/health`

**Prometheus metrics (future):**
- Add metrics exporter
- Configure Prometheus scraping
- Set up Grafana dashboards

## Advanced Usage

### Custom Network Configuration

Edit `docker-compose.yml` to customize network settings:

```yaml
networks:
  reader-isolated:
    ipam:
      config:
        - subnet: 172.32.0.0/24
          gateway: 172.32.0.1
```

### Multiple Instances

Run multiple deployments on same host:

```bash
# Copy deploy directory
cp -r deploy deploy-prod
cd deploy-prod

# Edit docker-compose.yml: change ports and container names
# Change: 6281->6381, 6282->6382, container names, volume name

docker-compose up -d
```

### Development vs Production

**Development:**
```yaml
# docker-compose.dev.yml
services:
  scraper:
    image: docs-scraper-mcp:latest
    restart: "no"
    environment:
      - DOCS_MCP_LOG_LEVEL=DEBUG
```

```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

## Next Steps

- Configure MCP client (Claude Desktop, etc.)
- Scrape your first documentation site
- Set up automated backups
- Monitor resource usage
- Plan for scaling (if needed)

## See Also

- [Build Documentation](../docker/README.md) - Building images
- [Main README](../README.md) - Project overview
- [Implementation Plan](../docs/plans/python-mcp-servers-implementation-plan.md) - Technical details
