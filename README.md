# Raspberry Pi Control Plane

A monorepo application for monitoring and managing Raspberry Pi devices, consisting of a Next.js frontend and a FastAPI backend.

## Project Structure

```
raspberry-control-plane/
├── apps/
│   ├── frontend/          # Next.js frontend application
│   │   ├── app/           # Next.js app directory
│   │   ├── public/        # Static assets
│   │   ├── Dockerfile     # Frontend Docker configuration
│   │   └── ...
│   └── backend/           # FastAPI backend application
│       ├── main.py        # FastAPI application
│       ├── requirements.txt
│       ├── Dockerfile     # Backend Docker configuration
│       └── ...
├── examples/              # Example scripts for Raspberry Pi
│   ├── raspberry-pi-sender.py
│   └── raspberry-pi-sender.sh
├── docker-compose.yml     # Multi-service Docker Compose configuration
└── README.md
```

## Features

- **Frontend**: Next.js application with real-time data visualization
- **Backend**: FastAPI REST API for receiving and managing Raspberry Pi data
- **Docker**: Full containerization with ARM64 support for Raspberry Pi
- **Real-time Updates**: Frontend automatically refreshes data every 5 seconds

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Docker BuildKit enabled (default in Docker 23.0+)

### Build and Run with Docker Compose

```bash
# Build and start both services
DOCKER_BUILDKIT=1 COMPOSE_DOCKER_CLI_BUILD=1 docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Access the Applications

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Development

### Frontend Development

```bash
cd apps/frontend
npm install
npm run dev
```

### Backend Development

```bash
cd apps/backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Sending Data from Raspberry Pi

### Python Script

```bash
# Install dependencies
pip install requests

# Edit the script to set your API URL and device ID
nano examples/raspberry-pi-sender.py

# Run the script
python3 examples/raspberry-pi-sender.py
```

### Shell Script

```bash
# Make executable
chmod +x examples/raspberry-pi-sender.sh

# Set environment variables
export API_URL="http://your-backend-ip:8000/api/data"
export DEVICE_ID="raspberry-pi-01"

# Run the script
./examples/raspberry-pi-sender.sh
```

## API Endpoints

- `GET /` - API information
- `GET /health` - Health check
- `POST /api/data` - Receive data from Raspberry Pi
- `GET /api/data` - Get all stored data (with optional `limit` query parameter)
- `GET /api/data/latest` - Get the most recent data
- `GET /api/data/device/{device_id}` - Get data for a specific device
- `DELETE /api/data` - Clear all stored data

## Docker Commands

### Build Individual Services

```bash
# Build backend
DOCKER_BUILDKIT=1 docker build --platform linux/arm64 -t raspberry-control-plane-backend ./apps/backend

# Build frontend
DOCKER_BUILDKIT=1 docker build --platform linux/arm64 -t raspberry-control-plane-frontend ./apps/frontend
```

### Run Individual Services

```bash
# Run backend
docker run -d -p 8000:8000 --name backend raspberry-control-plane-backend

# Run frontend
docker run -d -p 3000:3000 --name frontend raspberry-control-plane-frontend
```

## Architecture

- **Frontend**: Next.js 16 with React 19, TypeScript, and Tailwind CSS
- **Backend**: FastAPI with Python 3.11
- **Data Storage**: In-memory (replace with database for production)
- **Containerization**: Multi-stage Docker builds optimized for ARM64

## Production Considerations

1. **Database**: Replace in-memory storage with PostgreSQL, MongoDB, or similar
2. **Authentication**: Add authentication/authorization for API endpoints
3. **Environment Variables**: Use proper environment variable management
4. **Logging**: Implement structured logging
5. **Monitoring**: Add monitoring and alerting
6. **SSL/TLS**: Use HTTPS in production
7. **Rate Limiting**: Implement rate limiting for API endpoints

## License

MIT
