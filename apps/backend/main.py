from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uvicorn

app = FastAPI(
    title="Raspberry Pi Control Plane API",
    description="API for receiving and managing data from Raspberry Pi",
    version="1.0.0"
)

# CORS middleware to allow frontend to access the API
# Configured for both development and production environments
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Local development
        "http://frontend:3000",   # Docker internal network
        "http://matheusbarone.com",  # Production HTTP
        "https://matheusbarone.com",  # Production HTTPS
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class SensorData(BaseModel):
    sensor_id: str
    value: float
    unit: Optional[str] = None
    timestamp: Optional[datetime] = None

class RaspberryPiData(BaseModel):
    device_id: str
    sensor_data: List[SensorData]
    system_info: Optional[dict] = None
    timestamp: Optional[datetime] = None

class DataResponse(BaseModel):
    message: str
    received_at: datetime
    data_count: int

# In-memory storage (replace with database in production)
data_store: List[RaspberryPiData] = []

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Raspberry Pi Control Plane API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "receive_data": "/api/data",
            "get_data": "/api/data",
            "get_latest": "/api/data/latest"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "data_count": len(data_store)
    }

@app.post("/api/data", response_model=DataResponse)
async def receive_data(data: RaspberryPiData):
    """
    Receive data from Raspberry Pi
    
    This endpoint accepts sensor data and system information from the Raspberry Pi
    """
    # Add timestamp if not provided
    if not data.timestamp:
        data.timestamp = datetime.now()
    
    # Add timestamps to sensor data if not provided
    for sensor in data.sensor_data:
        if not sensor.timestamp:
            sensor.timestamp = datetime.now()
    
    # Store the data
    data_store.append(data)
    
    # Keep only last 1000 entries (adjust as needed)
    if len(data_store) > 1000:
        data_store.pop(0)
    
    return DataResponse(
        message="Data received successfully",
        received_at=data.timestamp,
        data_count=len(data.sensor_data)
    )

@app.get("/api/data")
async def get_all_data(limit: int = 100):
    """
    Get all stored data from Raspberry Pi
    
    Args:
        limit: Maximum number of entries to return (default: 100)
    """
    return {
        "count": len(data_store),
        "data": data_store[-limit:] if limit > 0 else data_store
    }

@app.get("/api/data/latest")
async def get_latest_data():
    """Get the most recent data from Raspberry Pi"""
    if not data_store:
        raise HTTPException(status_code=404, detail="No data available")
    
    return {
        "latest": data_store[-1],
        "total_count": len(data_store)
    }

@app.get("/api/data/device/{device_id}")
async def get_data_by_device(device_id: str):
    """Get all data for a specific device"""
    device_data = [entry for entry in data_store if entry.device_id == device_id]
    
    if not device_data:
        raise HTTPException(
            status_code=404,
            detail=f"No data found for device: {device_id}"
        )
    
    return {
        "device_id": device_id,
        "count": len(device_data),
        "data": device_data
    }

@app.delete("/api/data")
async def clear_data():
    """Clear all stored data (use with caution)"""
    count = len(data_store)
    data_store.clear()
    return {
        "message": "All data cleared",
        "cleared_count": count
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

