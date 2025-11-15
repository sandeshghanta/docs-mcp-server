#!/bin/bash
set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo -e "${BLUE}Building Docker images for docs-mcp-server-python${NC}"
echo

# Build scraper image
echo -e "${BLUE}📦 Building scraper image...${NC}"
docker build \
    -f "$SCRIPT_DIR/Dockerfile.scraper" \
    -t docs-scraper-mcp:latest \
    "$PROJECT_ROOT"

echo -e "${GREEN}✓ Scraper image built${NC}"
echo

# Build reader image
echo -e "${BLUE}📦 Building reader image...${NC}"
docker build \
    -f "$SCRIPT_DIR/Dockerfile.reader" \
    -t docs-reader-mcp:latest \
    "$PROJECT_ROOT"

echo -e "${GREEN}✓ Reader image built${NC}"
echo

# Display image info
echo -e "${BLUE}📋 Built images:${NC}"
docker images | grep -E "REPOSITORY|docs-.*-mcp"
echo

echo -e "${GREEN}✓ Build complete!${NC}"
echo -e "${YELLOW}Next steps:${NC}"
echo -e "  - Test locally: cd ../deploy && docker-compose up"
echo -e "  - Push to registry: ./push.sh"
