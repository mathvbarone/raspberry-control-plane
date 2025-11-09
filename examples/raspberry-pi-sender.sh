#!/bin/bash
# Example shell script to send data from Raspberry Pi to the Control Plane API

API_URL="${API_URL:-http://localhost:8000/api/data}"
DEVICE_ID="${DEVICE_ID:-raspberry-pi-01}"

# Function to read CPU temperature (Raspberry Pi)
get_cpu_temp() {
    if [ -f /sys/class/thermal/thermal_zone0/temp ]; then
        temp=$(cat /sys/class/thermal/thermal_zone0/temp)
        echo "scale=1; $temp/1000" | bc
    else
        echo "0"
    fi
}

# Function to send data
send_data() {
    cpu_temp=$(get_cpu_temp)
    timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    
    payload=$(cat <<EOF
{
  "device_id": "$DEVICE_ID",
  "sensor_data": [
    {
      "sensor_id": "cpu_temperature",
      "value": $cpu_temp,
      "unit": "°C",
      "timestamp": "$timestamp"
    }
  ],
  "system_info": {
    "cpu_temp": $cpu_temp,
    "hostname": "$(hostname)"
  },
  "timestamp": "$timestamp"
}
EOF
)
    
    curl -X POST "$API_URL" \
        -H "Content-Type: application/json" \
        -d "$payload" \
        -w "\nHTTP Status: %{http_code}\n" \
        -s
}

# Main loop
echo "Starting Raspberry Pi data sender..."
echo "Device ID: $DEVICE_ID"
echo "API URL: $API_URL"
echo "Press Ctrl+C to stop"
echo ""

while true; do
    send_data
    sleep 10
done

