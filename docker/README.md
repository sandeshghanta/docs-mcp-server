# Docker Image Building

This directory contains Dockerfiles and build scripts for creating containerized versions of the documentation MCP servers.

## Quick Start

```bash
# Build both images
./build.sh

# Push to registry (configure REGISTRY first)
export REGISTRY=ghcr.io/yourusername
./push.sh
```

## Image Structure

Both images use **multi-stage builds** for optimization:

### Stage 1: Builder
- Base: `python:3.10-slim`
- Installs `uv` for fast dependency resolution
- Copies source code and dependencies
- Runs `uv sync --no-dev` for production packages

### Stage 2: Runtime
- Base: `python:3.10-slim` (clean image)
- Copies only the `.venv` from builder
- Copies source code
- Creates non-root user (`mcp`)
- Sets up environment variables
- Exposes MCP server port

### Image Sizes

Typical sizes after multi-stage build:
- Scraper: ~250-300 MB
- Reader: ~250-300 MB

## Building Images

### Build All Images

```bash
./build.sh
```

This builds:
- `docs-scraper-mcp:latest`
- `docs-reader-mcp:latest`

### Build Individual Images

```bash
# Scraper only
docker build -f Dockerfile.scraper -t docs-scraper-mcp:latest ..

# Reader only
docker build -f Dockerfile.reader -t docs-reader-mcp:latest ..
```

### Build with Custom Tags

```bash
docker build -f Dockerfile.scraper -t docs-scraper-mcp:v1.0.0 ..
docker build -f Dockerfile.reader -t docs-reader-mcp:v1.0.0 ..
```

### Build for Specific Platform

```bash
# For ARM64 (Apple Silicon)
docker build --platform linux/arm64 -f Dockerfile.scraper -t docs-scraper-mcp:latest ..

# For AMD64 (Intel/AMD)
docker build --platform linux/amd64 -f Dockerfile.scraper -t docs-scraper-mcp:latest ..

# Multi-platform build
docker buildx build --platform linux/amd64,linux/arm64 -f Dockerfile.scraper -t docs-scraper-mcp:latest ..
```

## Pushing to Registry

### Configure Registry

Set the registry URL and credentials:

```bash
# GitHub Container Registry
export REGISTRY=ghcr.io/yourusername

# Docker Hub
export REGISTRY=docker.io/yourusername

# Login (if needed)
docker login ghcr.io
```

### Push Images

```bash
# Push with default settings
./push.sh

# Push with custom version
VERSION=v1.0.0 ./push.sh

# Push to custom registry
REGISTRY=ghcr.io/myorg VERSION=v1.0.0 ./push.sh
```

### SHA Pinning for Security

After pushing, the script displays SHA-pinned references:

```
Scraper:
  ghcr.io/yourusername/docs-scraper-mcp@sha256:abc123...

Reader:
  ghcr.io/yourusername/docs-reader-mcp@sha256:def456...
```

**Update `deploy/docker-compose.yml` with these SHA-pinned references** for reproducible, secure deployments.

## Dockerfile Details

### Dockerfile.scraper

**Purpose:** Builds the documentation scraping server

**Entry Point:** `python scraper/server.py`

**Exposed Port:** 6281

**Key Features:**
- Multi-stage build for smaller images
- Non-root user for security
- Unbuffered Python output for better logging
- Health check included

### Dockerfile.reader

**Purpose:** Builds the documentation reading/search server

**Entry Point:** `python reader/server.py`

**Exposed Port:** 6282

**Key Features:**
- Same optimization as scraper
- Designed for network isolation
- Health check included

## Environment Variables

Both images support these environment variables:

```bash
# Database location
DOCS_MCP_DB_PATH=/data/documentation.db

# Scraper-specific
DOCS_MCP_USER_AGENT="MyBot/1.0"
DOCS_MCP_TIMEOUT=30
DOCS_MCP_DELAY=0.5
DOCS_MCP_MAX_DEPTH=3
DOCS_MCP_MAX_PAGES=100

# Logging
DOCS_MCP_LOG_LEVEL=INFO
PYTHONUNBUFFERED=1
```

## Development

### Building for Local Testing

```bash
# Build locally
./build.sh

# Test scraper
docker run --rm -p 6281:6281 docs-scraper-mcp:latest

# Test reader
docker run --rm -p 6282:6282 docs-reader-mcp:latest
```

### Inspecting Images

```bash
# Image size
docker images docs-*-mcp

# Image layers
docker history docs-scraper-mcp:latest

# Image details
docker inspect docs-scraper-mcp:latest

# Run shell inside image
docker run --rm -it docs-scraper-mcp:latest /bin/bash
```

### Debugging Build Issues

```bash
# Build with no cache
docker build --no-cache -f Dockerfile.scraper -t docs-scraper-mcp:latest ..

# Build with progress output
docker build --progress=plain -f Dockerfile.scraper -t docs-scraper-mcp:latest ..

# Stop at specific stage
docker build --target builder -f Dockerfile.scraper -t scraper-builder ..
```

## Security Considerations

### Non-Root User

Both images run as user `mcp` (UID 1000) for security:

```dockerfile
RUN useradd -m -u 1000 mcp
USER mcp
```

### Minimal Base Image

Uses `python:3.10-slim` to reduce attack surface:
- Smaller image size
- Fewer installed packages
- Reduced vulnerability exposure

### Production Dependencies Only

Multi-stage build ensures only production dependencies are included:

```dockerfile
RUN uv sync --no-dev
```

### Image Scanning

Scan images for vulnerabilities:

```bash
# Using Docker Scout
docker scout cves docs-scraper-mcp:latest

# Using Trivy
trivy image docs-scraper-mcp:latest
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Build and Push Docker Images

on:
  push:
    branches: [main]
    tags: ['v*']

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Log in to GitHub Container Registry
        uses: docker/login-action@v2
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build images
        run: cd docker && ./build.sh

      - name: Push images
        env:
          REGISTRY: ghcr.io/${{ github.repository_owner }}
          VERSION: ${{ github.ref_name }}
        run: cd docker && ./push.sh
```

## Troubleshooting

### Build Fails: "Cannot find module"

**Cause:** Source code not copied correctly

**Fix:** Ensure you're building from project root:
```bash
docker build -f docker/Dockerfile.scraper -t docs-scraper-mcp:latest .
```

### Build Fails: "uv: command not found"

**Cause:** Docker cache issue

**Fix:** Clear cache and rebuild:
```bash
docker build --no-cache -f Dockerfile.scraper -t docs-scraper-mcp:latest ..
```

### Image Too Large

**Cause:** Build artifacts or cache not cleaned

**Fix:** Multi-stage build already optimizes this. Check for:
- Unnecessary files in COPY commands
- Large dependencies in pyproject.toml

### Permission Denied in Container

**Cause:** File ownership issues

**Fix:** Ensure files are readable by `mcp` user (UID 1000)

## Next Steps

After building images:

1. **Test locally:** `docker run -p 6281:6281 docs-scraper-mcp:latest`
2. **Deploy:** See [../deploy/README.md](../deploy/README.md)
3. **Configure MCP client:** See main README.md

## See Also

- [Deployment Guide](../deploy/README.md) - Running the containers
- [Main README](../README.md) - Project overview
- [Implementation Plan](../docs/plans/python-mcp-servers-implementation-plan.md) - Architecture details
