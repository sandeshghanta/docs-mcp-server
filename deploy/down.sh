#!/bin/bash
# Teardown script for docs-mcp-server containers
# Stops and optionally removes all resources

set -e

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}=== Stopping docs-mcp-server containers ===${NC}"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Parse command line arguments
REMOVE_VOLUMES=false
REMOVE_IMAGES=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -v|--volumes)
            REMOVE_VOLUMES=true
            shift
            ;;
        -i|--images)
            REMOVE_IMAGES=true
            shift
            ;;
        --clean)
            REMOVE_VOLUMES=true
            REMOVE_IMAGES=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  -v, --volumes    Remove volumes (deletes database)"
            echo "  -i, --images     Remove Docker images"
            echo "  --clean          Remove both volumes and images"
            echo "  -h, --help       Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0               Stop containers only"
            echo "  $0 -v            Stop and remove volumes"
            echo "  $0 --clean       Complete cleanup"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Warning for destructive operations
if [ "$REMOVE_VOLUMES" = true ]; then
    echo -e "${RED}WARNING: This will delete the database and all scraped documentation!${NC}"
    read -p "Are you sure? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Cancelled."
        exit 1
    fi
fi

# Stop containers
echo -e "${GREEN}Stopping containers...${NC}"
if [ "$REMOVE_VOLUMES" = true ]; then
    docker-compose down -v
else
    docker-compose down
fi

# Remove images if requested
if [ "$REMOVE_IMAGES" = true ]; then
    echo -e "${GREEN}Removing Docker images...${NC}"
    docker rmi docs-scraper-mcp:latest docs-reader-mcp:latest 2>/dev/null || echo "Images not found or already removed"
fi

# Show status
echo ""
echo -e "${GREEN}=== Teardown Complete ===${NC}"

if [ "$REMOVE_VOLUMES" = true ]; then
    echo -e "${YELLOW}Volumes removed: Database deleted${NC}"
fi

if [ "$REMOVE_IMAGES" = true ]; then
    echo -e "${YELLOW}Images removed${NC}"
fi

# Show restart command
echo ""
echo -e "${YELLOW}To start again:${NC} ./up.sh"

if [ "$REMOVE_IMAGES" = true ]; then
    echo -e "${YELLOW}To rebuild images:${NC} cd ../docker && ./build.sh"
fi
