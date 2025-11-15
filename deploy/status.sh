#!/bin/bash
# Status script for docs-mcp-server containers
# Shows current state of services

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo -e "${BLUE}=== docs-mcp-server Status ===${NC}"
echo ""

# Check if containers are running
if ! docker-compose ps | grep -q "Up"; then
    echo -e "${RED}Containers are not running${NC}"
    echo ""
    echo -e "${YELLOW}To start:${NC} ./up.sh"
    exit 0
fi

# Show container status
echo -e "${GREEN}Container Status:${NC}"
docker-compose ps
echo ""

# Show service URLs
echo -e "${GREEN}Service URLs:${NC}"
echo -e "  Scraper: ${BLUE}http://localhost:6281${NC}"
echo -e "  Reader:  ${BLUE}http://localhost:6282${NC}"
echo ""

# Show resource usage
echo -e "${GREEN}Resource Usage:${NC}"
docker stats --no-stream docs-scraper-mcp docs-reader-mcp 2>/dev/null || echo "Could not fetch stats"
echo ""

# Check database
if [ -f "./data/documentation.db" ]; then
    DB_SIZE=$(du -h ./data/documentation.db | cut -f1)
    echo -e "${GREEN}Database:${NC}"
    echo -e "  Location: ./data/documentation.db"
    echo -e "  Size: ${DB_SIZE}"
else
    echo -e "${YELLOW}Database not yet created${NC}"
fi
echo ""

# Show common commands
echo -e "${GREEN}Common Commands:${NC}"
echo -e "  View logs:    ${BLUE}docker-compose logs -f${NC}"
echo -e "  Stop:         ${BLUE}./down.sh${NC}"
echo -e "  Restart:      ${BLUE}docker-compose restart${NC}"
