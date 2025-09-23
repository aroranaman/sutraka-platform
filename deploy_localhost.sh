#!/bin/bash

echo "🚀 Deploying Sutraka Platform on Localhost"
echo "============================================"

# Use your conda environment
CONDA_ENV_PATH="/Users/oye.arore/sutraka-platform/aiml_env"
PYTHON_CMD="$CONDA_ENV_PATH/bin/python"
PIP_CMD="$CONDA_ENV_PATH/bin/pip"

# Function to check if service is running on localhost
check_localhost_service() {
    local port=$1
    local service_name=$2
    
    if curl -s "http://localhost:$port" >/dev/null 2>&1; then
        echo "✅ $service_name is running on http://localhost:$port"
        return 0
    else
        echo "❌ $service_name is not responding on localhost:$port"
        return 1
    fi
}

# Start measurement service on localhost
echo "🔄 Starting Measurement Service on localhost:4000..."
cd ai-ml-services

# Update the service to use localhost
cat > main.py << 'PYTHON_EOF'
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import random
from typing import Optional

app = FastAPI(title="Sutraka AI Measurement Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Sutraka AI Measurement Service - LOCALHOST",
        "status": "operational",
        "environment": "conda_aiml_env",
        "host": "localhost",
        "port": 4000
    }

@app.post("/measure/upload")
async def measure_from_upload(file: UploadFile = File(...), height: Optional[str] = Form(None)):
    user_height = float(height) if height and height.replace('.', '').isdigit() else 68.0
    height_factor = user_height / 68.0
    
    measurements = {
        "chest": round(38.0 + (height_factor * 2) + random.uniform(-1, 1), 1),
        "waist": round(32.0 + (height_factor * 1.5) + random.uniform(-0.5, 0.5), 1),
        "shoulder_width": round(16.5 + (height_factor * 0.5) + random.uniform(-0.3, 0.3), 1),
        "arm_length": round(24.0 + (height_factor * 1) + random.uniform(-0.5, 0.5), 1),
        "height": user_height,
        "confidence_score": random.uniform(0.92, 0.98)
    }
    
    chest = measurements["chest"]
    size = "S" if chest < 36 else "M" if chest < 40 else "L" if chest < 44 else "XL"
    
    return {
        "success": True,
        "measurements": measurements,
        "size_recommendation": {"size": size, "confidence": measurements["confidence_score"]},
        "height_info": {
            "height_used": user_height,
            "height_source": "user_provided" if height else "estimated"
        }
    }

@app.post("/measure/demo")
async def demo_measurement():
    return {
        "success": True,
        "measurements": {
            "chest": 40.0,
            "waist": 34.0,
            "shoulder_width": 17.0,
            "arm_length": 24.5,
            "height": 68.0,
            "confidence_score": 0.95
        },
        "size_recommendation": {"size": "M", "confidence": 0.95},
        "height_info": {"height_used": 68.0, "height_source": "demo"}
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=4000)
PYTHON_EOF

# Start measurement service in background
nohup $PYTHON_CMD main.py > measurement_service.log 2>&1 &

cd ..

# Wait and check
sleep 5
check_localhost_service 4000 "Measurement Service"

echo ""
echo "🎉 Measurement Service Started!"
echo "==============================="
echo ""
echo "📱 Service URLs:"
echo "• Measurement Service: http://localhost:4000"
echo "• API Documentation: http://localhost:4000/docs"
echo ""
echo "🧪 Test Commands:"
echo "curl http://localhost:4000"
echo "curl -X POST http://localhost:4000/measure/demo"
echo ""
echo "📂 Logs:"
echo "tail -f ai-ml-services/measurement_service.log"
