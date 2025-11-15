#!/bin/bash
set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Configuration (can be overridden by environment)
REGISTRY="${REGISTRY:-ghcr.io/yourusername}"
VERSION="${VERSION:-latest}"

echo -e "${BLUE}Pushing Docker images to registry${NC}"
echo -e "Registry: ${YELLOW}$REGISTRY${NC}"
echo -e "Version: ${YELLOW}$VERSION${NC}"
echo

# Check if images exist locally
if ! docker image inspect docs-scraper-mcp:latest > /dev/null 2>&1; then
    echo -e "${RED}✗ Image docs-scraper-mcp:latest not found${NC}"
    echo -e "${YELLOW}  Run ./build.sh first${NC}"
    exit 1
fi

if ! docker image inspect docs-reader-mcp:latest > /dev/null 2>&1; then
    echo -e "${RED}✗ Image docs-reader-mcp:latest not found${NC}"
    echo -e "${YELLOW}  Run ./build.sh first${NC}"
    exit 1
fi

# Tag scraper image
echo -e "${BLUE}🏷️  Tagging scraper image...${NC}"
docker tag docs-scraper-mcp:latest "$REGISTRY/docs-scraper-mcp:$VERSION"
echo -e "${GREEN}✓ Tagged${NC}"

# Tag reader image
echo -e "${BLUE}🏷️  Tagging reader image...${NC}"
docker tag docs-reader-mcp:latest "$REGISTRY/docs-reader-mcp:$VERSION"
echo -e "${GREEN}✓ Tagged${NC}"
echo

# Push scraper image
echo -e "${BLUE}⬆️  Pushing scraper image...${NC}"
docker push "$REGISTRY/docs-scraper-mcp:$VERSION"
echo -e "${GREEN}✓ Scraper pushed${NC}"
echo

# Push reader image
echo -e "${BLUE}⬆️  Pushing reader image...${NC}"
docker push "$REGISTRY/docs-reader-mcp:$VERSION"
echo -e "${GREEN}✓ Reader pushed${NC}"
echo

# Get SHA digests for pinning
echo -e "${BLUE}📌 SHA-pinned image references:${NC}"
echo

SCRAPER_DIGEST=$(docker inspect --format='{{index .RepoDigests 0}}' "$REGISTRY/docs-scraper-mcp:$VERSION" 2>/dev/null || echo "N/A")
READER_DIGEST=$(docker inspect --format='{{index .RepoDigests 0}}' "$REGISTRY/docs-reader-mcp:$VERSION" 2>/dev/null || echo "N/A")

echo -e "${YELLOW}Scraper:${NC}"
echo "  $SCRAPER_DIGEST"
echo

echo -e "${YELLOW}Reader:${NC}"
echo "  $READER_DIGEST"
echo

echo -e "${GREEN}✓ Push complete!${NC}"
echo -e "${YELLOW}Next steps:${NC}"
echo -e "  - Update deploy/docker-compose.yml with SHA-pinned references above"
echo -e "  - Test deployment: cd ../deploy && docker-compose up"
