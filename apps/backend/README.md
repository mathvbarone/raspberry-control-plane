# Backend API

FastAPI backend for receiving and managing data from Raspberry Pi devices.

## Endpoints

- `GET /` - API information
- `GET /health` - Health check
- `POST /api/data` - Receive data from Raspberry Pi
- `GET /api/data` - Get all stored data (with optional `limit` query parameter)
- `GET /api/data/latest` - Get the most recent data
- `GET /api/data/device/{device_id}` - Get data for a specific device
- `DELETE /api/data` - Clear all stored data

## API Documentation

When running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Data Format

### POST /api/data

```json
{
  "device_id": "raspberry-pi-01",
  "sensor_data": [
    {
      "sensor_id": "temperature",
      "value": 25.5,
      "unit": "°C",
      "timestamp": "2024-01-01T12:00:00"
    },
    {
      "sensor_id": "humidity",
      "value": 60.0,
      "unit": "%"
    }
  ],
  "system_info": {
    "cpu_temp": 45.2,
    "memory_usage": 512
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

## Development

### Local Development

```bash
cd apps/backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Docker

```bash
docker build -t raspberry-control-plane-backend .
docker run -p 8000:8000 raspberry-control-plane-backend
```

