# Docker Build and Run Instructions

This guide provides instructions for building, executing, and accessing the monorepo application using Docker BuildKit with ARM64 architecture support (compatible with Raspberry Pi).

## Prerequisites

- Docker installed (version 20.10+ recommended)
- Docker BuildKit enabled (enabled by default in Docker 23.0+)

## Enable BuildKit (if not already enabled)

BuildKit is enabled by default in recent Docker versions. To ensure it's enabled:

```bash
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1
```

Or add to your `~/.bashrc` or `~/.zshrc`:
```bash
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1
```

## Method 1: Using Docker Compose (Recommended)

### Build and Run All Services

Build and start both frontend and backend services:

```bash
DOCKER_BUILDKIT=1 COMPOSE_DOCKER_CLI_BUILD=1 docker-compose up -d --build
```

Or if BuildKit is already enabled:
```bash
docker-compose up -d --build
```

### Access the Applications

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop Services

```bash
docker-compose down
```

## Method 2: Build Individual Services

### Build Backend

```bash
DOCKER_BUILDKIT=1 docker build \
  --platform linux/arm64 \
  -t raspberry-control-plane-backend:latest \
  ./apps/backend
```

### Build Frontend

```bash
DOCKER_BUILDKIT=1 docker build \
  --platform linux/arm64 \
  -t raspberry-control-plane-frontend:latest \
  ./apps/frontend
```

### Run Individual Services

#### Backend

```bash
docker run -d \
  --name raspberry-control-plane-backend \
  --platform linux/arm64 \
  -p 8000:8000 \
  --restart unless-stopped \
  raspberry-control-plane-backend:latest
```

#### Frontend

```bash
docker run -d \
  --name raspberry-control-plane-frontend \
  --platform linux/arm64 \
  -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=http://localhost:8000 \
  --restart unless-stopped \
  raspberry-control-plane-frontend:latest
```

## Container Management

### View Running Containers

```bash
docker ps
```

Or with docker-compose:
```bash
docker-compose ps
```

### View Container Logs

```bash
# Backend
docker logs raspberry-control-plane-backend

# Frontend
docker logs raspberry-control-plane-frontend
```

Or with docker-compose:
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop Containers

```bash
# Individual
docker stop raspberry-control-plane-backend
docker stop raspberry-control-plane-frontend

# All with docker-compose
docker-compose down
```

### Remove Containers

```bash
# Individual
docker rm raspberry-control-plane-backend
docker rm raspberry-control-plane-frontend

# All with docker-compose
docker-compose down
```

### Restart Containers

```bash
# Individual
docker restart raspberry-control-plane-backend
docker restart raspberry-control-plane-frontend

# All with docker-compose
docker-compose restart
```

## Exec into Containers

### Backend Container

```bash
docker exec -it raspberry-control-plane-backend sh
```

Or with docker-compose:
```bash
docker-compose exec backend sh
```

### Frontend Container

```bash
docker exec -it raspberry-control-plane-frontend sh
```

Or with docker-compose:
```bash
docker-compose exec frontend sh
```

## Multi-Architecture Build (Optional)

If you want to build for multiple architectures (ARM64 and AMD64):

### Set up buildx builder (first time only)

```bash
docker buildx create --name multiarch --use
docker buildx inspect --bootstrap
```

### Build for multiple platforms

```bash
# Backend
docker buildx build \
  --platform linux/arm64,linux/amd64 \
  -t raspberry-control-plane-backend:latest \
  --load \
  ./apps/backend

# Frontend
docker buildx build \
  --platform linux/arm64,linux/amd64 \
  -t raspberry-control-plane-frontend:latest \
  --load \
  ./apps/frontend
```

Note: `--load` only works for single platform. For multi-platform, use `--push` to push to a registry.

## Troubleshooting

### Check if BuildKit is enabled

```bash
docker buildx version
```

### Verify ARM64 architecture

After building, check the image architecture:
```bash
docker inspect raspberry-control-plane-backend:latest | grep Architecture
docker inspect raspberry-control-plane-frontend:latest | grep Architecture
```

### View build progress

BuildKit provides better build output. If you want more verbose output:
```bash
DOCKER_BUILDKIT=1 docker build --progress=plain --platform linux/arm64 -t raspberry-control-plane-backend:latest ./apps/backend
```

### Port already in use

If ports 3000 or 8000 are already in use, modify the port mapping in `docker-compose.yml`:

```yaml
ports:
  - "3001:3000"  # Frontend on different port
  - "8001:8000"  # Backend on different port
```

### Frontend can't connect to backend

If running services separately, make sure:
1. Backend is running and accessible
2. Frontend has correct `NEXT_PUBLIC_API_URL` environment variable
3. CORS is properly configured in backend (already set for localhost:3000)

### Check service health

```bash
# Backend health
curl http://localhost:8000/health

# Backend API info
curl http://localhost:8000/
```

### Rebuild after code changes

```bash
# Rebuild and restart all services
docker-compose up -d --build

# Rebuild specific service
docker-compose build backend
docker-compose up -d backend
```
