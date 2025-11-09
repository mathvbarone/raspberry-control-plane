#!/usr/bin/env python3
"""
Example script to send data from Raspberry Pi to the Control Plane API
"""

import requests
import json
from datetime import datetime
import time
import random

# Configuration
API_URL = "http://localhost:8000/api/data"  # Change to your backend URL
DEVICE_ID = "raspberry-pi-01"  # Change to your device ID

def get_sensor_data():
    """
    Simulate sensor data reading
    Replace this with actual sensor reading code
    """
    return [
        {
            "sensor_id": "temperature",
            "value": round(20 + random.uniform(-5, 10), 2),
            "unit": "°C"
        },
        {
            "sensor_id": "humidity",
            "value": round(40 + random.uniform(-10, 20), 2),
            "unit": "%"
        },
        {
            "sensor_id": "pressure",
            "value": round(1013 + random.uniform(-10, 10), 2),
            "unit": "hPa"
        }
    ]

def get_system_info():
    """
    Get system information
    Replace with actual system monitoring code
    """
    try:
        # Example: Read CPU temperature (Raspberry Pi specific)
        # with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
        #     cpu_temp = int(f.read()) / 1000.0
        
        return {
            "cpu_temp": round(40 + random.uniform(-5, 10), 2),
            "memory_usage_mb": random.randint(200, 800),
            "disk_usage_percent": round(random.uniform(20, 80), 2)
        }
    except Exception as e:
        print(f"Error reading system info: {e}")
        return None

def send_data():
    """Send data to the API"""
    sensor_data = get_sensor_data()
    system_info = get_system_info()
    
    payload = {
        "device_id": DEVICE_ID,
        "sensor_data": sensor_data,
        "system_info": system_info,
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        response = requests.post(
            API_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        response.raise_for_status()
        result = response.json()
        print(f"✓ Data sent successfully: {result['message']} ({result['data_count']} sensors)")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ Error sending data: {e}")
        return False

def main():
    """Main loop"""
    print(f"Starting Raspberry Pi data sender...")
    print(f"Device ID: {DEVICE_ID}")
    print(f"API URL: {API_URL}")
    print(f"Press Ctrl+C to stop\n")
    
    try:
        while True:
            send_data()
            time.sleep(10)  # Send data every 10 seconds
    except KeyboardInterrupt:
        print("\nStopping data sender...")

if __name__ == "__main__":
    main()

