#!/bin/bash
# Startup script for docs-mcp-server containers
# Brings up scraper and reader MCP servers

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Starting docs-mcp-server containers ===${NC}"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Create data directory if it doesn't exist
if [ ! -d "./data" ]; then
    echo -e "${YELLOW}Creating data directory...${NC}"
    mkdir -p ./data
fi

# Check if .env exists, if not copy from example
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}No .env file found. Using defaults from .env.example${NC}"
    echo -e "${YELLOW}(You can customize by copying .env.example to .env)${NC}"
fi

# Check if images exist
if ! docker images | grep -q "docs-scraper-mcp" || ! docker images | grep -q "docs-reader-mcp"; then
    echo -e "${YELLOW}Warning: Docker images not found locally.${NC}"
    echo -e "${YELLOW}Please build images first by running:${NC}"
    echo -e "${YELLOW}  cd ../docker && ./build.sh${NC}"
    echo ""
    read -p "Do you want to continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start containers
echo -e "${GREEN}Starting containers...${NC}"
docker-compose up -d

# Wait a bit for containers to be ready
sleep 2

# Show status
echo ""
echo -e "${GREEN}=== Container Status ===${NC}"
docker-compose ps

# Show service URLs
echo ""
echo -e "${GREEN}=== Services Ready ===${NC}"
echo -e "Scraper MCP Server: ${BLUE}http://localhost:6281${NC}"
echo -e "Reader MCP Server:  ${BLUE}http://localhost:6282${NC}"

# Show logs command
echo ""
echo -e "${YELLOW}To view logs:${NC} docker-compose logs -f"
echo -e "${YELLOW}To stop:${NC} ./down.sh"
