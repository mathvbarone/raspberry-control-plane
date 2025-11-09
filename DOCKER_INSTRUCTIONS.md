# Docker Build and Run Instructions

This guide provides instructions for building, executing, and accessing the monorepo application using Docker BuildKit with ARM64 architecture support (compatible with Raspberry Pi).

## Architecture Overview

The application consists of three services:
- **Backend**: FastAPI server (internal only, not exposed to host)
- **Frontend**: Next.js application (accessible on port 3000 and via nginx)
- **Nginx**: Reverse proxy (exposed on port 80, routes traffic to backend/frontend)

All services communicate through a shared Docker network (`app-network`).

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

Build and start all services (backend, frontend, and nginx):

```bash
DOCKER_BUILDKIT=1 COMPOSE_DOCKER_CLI_BUILD=1 docker compose up -d --build
```

Or if BuildKit is already enabled:
```bash
docker compose up -d --build
```

This will start:
- **Backend**: FastAPI server (internal, not directly accessible)
- **Frontend**: Next.js application
- **Nginx**: Reverse proxy

### Access the Applications

**Via Nginx (Port 80) - Recommended for Production:**
- **Frontend**: http://localhost/
- **API Endpoints**: http://localhost/api/data
- **Health Check**: http://localhost/health
- **API Documentation**: Not directly accessible (backend is internal)

**Direct Frontend Access (Port 3000) - For Development:**
- **Frontend**: http://localhost:3000

**Note**: Backend is not directly accessible from the host. All backend access must go through nginx on port 80.

### Nginx Routing

The nginx reverse proxy routes requests as follows:
- `/api/*` → Backend container (port 8000)
- `/health` → Backend container (port 8000)
- `/*` (all other paths) → Frontend container (port 3000)

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f nginx
```

### Stop Services

```bash
docker compose down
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

**Note**: Running services individually is not recommended as they depend on each other and the shared network. Use docker-compose for proper orchestration.

#### Backend (Internal Only)

```bash
docker run -d \
  --name raspberry-control-plane-backend \
  --platform linux/arm64 \
  --network raspberry-control-plane_app-network \
  --restart unless-stopped \
  raspberry-control-plane-backend:latest
```

**Note**: Backend is not exposed to host. Access via nginx or from within Docker network.

#### Frontend

```bash
docker run -d \
  --name raspberry-control-plane-frontend \
  --platform linux/arm64 \
  -p 3000:3000 \
  --network raspberry-control-plane_app-network \
  -e NODE_ENV=production \
  -e NEXT_PUBLIC_API_URL=http://matheusbarone.com \
  --restart unless-stopped \
  raspberry-control-plane-frontend:latest
```

**Note**: Frontend requires `NEXT_PUBLIC_API_URL` to be set at build time. For individual builds, use:
```bash
docker build --build-arg NEXT_PUBLIC_API_URL=http://matheusbarone.com -t raspberry-control-plane-frontend:latest ./apps/frontend
```

#### Nginx

```bash
docker run -d \
  --name raspberry-control-plane-nginx \
  -p 80:80 \
  --network raspberry-control-plane_app-network \
  -v $(pwd)/nginx/nginx.conf:/etc/nginx/nginx.conf:ro \
  --restart unless-stopped \
  nginx:alpine
```

## Container Management

### View Running Containers

```bash
docker ps
```

Or with docker-compose:
```bash
docker compose ps
```

### View Container Logs

```bash
# Backend
docker logs raspberry-control-plane-backend

# Frontend
docker logs raspberry-control-plane-frontend

# Nginx
docker logs raspberry-control-plane-nginx
```

Or with docker-compose:
```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f nginx
```

### Stop Containers

```bash
# Individual
docker stop raspberry-control-plane-backend
docker stop raspberry-control-plane-frontend
docker stop raspberry-control-plane-nginx

# All with docker-compose
docker compose down
```

### Remove Containers

```bash
# Individual
docker rm raspberry-control-plane-backend
docker rm raspberry-control-plane-frontend
docker rm raspberry-control-plane-nginx

# All with docker-compose
docker compose down
```

### Restart Containers

```bash
# Individual
docker restart raspberry-control-plane-backend
docker restart raspberry-control-plane-frontend
docker restart raspberry-control-plane-nginx

# All with docker-compose
docker compose restart
```

## Exec into Containers

### Backend Container

```bash
docker exec -it raspberry-control-plane-backend sh
```

Or with docker-compose:
```bash
docker compose exec backend sh
```

### Frontend Container

```bash
docker exec -it raspberry-control-plane-frontend sh
```

Or with docker-compose:
```bash
docker compose exec frontend sh
```

### Nginx Container

```bash
docker exec -it raspberry-control-plane-nginx sh
```

Or with docker-compose:
```bash
docker compose exec nginx sh
```

**Note**: To test nginx configuration:
```bash
docker compose exec nginx nginx -t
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

If ports 80 or 3000 are already in use, modify the port mapping in `docker-compose.yml`:

```yaml
# For nginx (main entry point)
nginx:
  ports:
    - "8080:80"  # Use port 8080 instead of 80

# For frontend (direct access)
frontend:
  ports:
    - "3001:3000"  # Use port 3001 instead of 3000
```

**Note**: Backend port 8000 is not exposed to host (internal only). If you need to access backend directly for debugging, temporarily add:
```yaml
backend:
  ports:
    - "8000:8000"
```

### Frontend can't connect to backend

**Symptoms**: CORS errors or failed API requests in browser console.

**Solutions**:
1. **Check nginx routing**: Verify nginx is running and routing `/api/*` to backend
   ```bash
   curl http://localhost/api/data?limit=10
   ```

2. **Check backend health**: Test backend through nginx
   ```bash
   curl http://localhost/health
   ```

3. **Verify environment variable**: Frontend uses `NEXT_PUBLIC_API_URL=http://matheusbarone.com`
   - This is set at **build time** - requires rebuild to change
   - Check built bundle: `docker compose exec frontend cat /app/.next/static/chunks/*.js | grep matheusbarone`

4. **Check CORS configuration**: Backend allows:
   - `http://matheusbarone.com`
   - `https://matheusbarone.com`
   - `http://localhost:3000` (for development)

5. **Test internal connectivity**: From nginx container
   ```bash
   docker compose exec nginx wget -O- http://backend:8000/health
   ```

### Check service health

```bash
# Backend health (via nginx)
curl http://localhost/health

# Backend API info (via nginx)
curl http://localhost/api/data?limit=10

# Frontend (direct access)
curl http://localhost:3000/

# Frontend (via nginx)
curl http://localhost/

# Test nginx routing
curl -v http://localhost/api/data?limit=10
curl -v http://localhost/health
curl -v http://localhost/
```

**Note**: Backend is not directly accessible on port 8000. Use nginx on port 80 instead.

### Rebuild after code changes

```bash
# Rebuild and restart all services
docker compose up -d --build

# Rebuild specific service
docker compose build backend
docker compose up -d backend

# Rebuild frontend (required if NEXT_PUBLIC_API_URL changes)
docker compose build frontend
docker compose up -d frontend

# Rebuild nginx (if nginx.conf changes, just restart)
docker compose restart nginx
```

### Verify Nginx Configuration

After modifying `nginx/nginx.conf`:
```bash
# Test nginx config syntax
docker compose exec nginx nginx -t

# Reload nginx (no downtime)
docker compose exec nginx nginx -s reload

# Or restart nginx container
docker compose restart nginx
```

### Production Configuration

The setup is configured for production with:
- **Domain**: `matheusbarone.com`
- **Frontend API URL**: `http://matheusbarone.com` (baked into frontend bundle)
- **Nginx**: Routes all traffic on port 80
- **Backend**: Internal only, accessed via nginx

**For Cloudflare Tunnel**:
- Point tunnel to: `http://localhost:80`
- Nginx will handle routing to backend/frontend
- Cloudflare handles HTTPS → HTTP conversion
