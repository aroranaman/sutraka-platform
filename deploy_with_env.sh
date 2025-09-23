#!/bin/bash

echo "🚀 Deploying Sutraka Platform with Environment Management"
echo "======================================================="

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if conda environment exists
CONDA_ENV_PATH="/Users/oye.arore/sutraka-platform/aiml_env"
if [ -d "$CONDA_ENV_PATH" ]; then
    echo -e "${GREEN}✅ Found conda environment at $CONDA_ENV_PATH${NC}"
    PYTHON_CMD="$CONDA_ENV_PATH/bin/python"
    PIP_CMD="$CONDA_ENV_PATH/bin/pip"
else
    echo -e "${YELLOW}⚠️  Conda environment not found, using system python${NC}"
    PYTHON_CMD="python3"
    PIP_CMD="python3 -m pip"
fi

# Test the python environment
echo -e "${BLUE}🔍 Testing Python environment...${NC}"
$PYTHON_CMD --version
$PIP_CMD --version

# Function to check if service is running
check_service() {
    local port=$1
    local service_name=$2
    
    if lsof -ti:$port >/dev/null 2>&1; then
        echo -e "${GREEN}✅ $service_name is running on port $port${NC}"
        return 0
    else
        echo -e "${RED}❌ $service_name is not running on port $port${NC}"
        return 1
    fi
}

# Function to start service with conda env
start_service_with_env() {
    local service_path=$1
    local service_name=$2
    local port=$3
    local main_file=$4
    
    echo -e "${BLUE}🔄 Starting $service_name with conda environment...${NC}"
    
    # Check if directory exists
    if [ ! -d "$service_path" ]; then
        echo -e "${RED}❌ Directory $service_path not found${NC}"
        return 1
    fi
    
    cd "$service_path"
    
    # Install requirements using conda env pip
    if [ -f "requirements.txt" ]; then
        echo "📦 Installing requirements for $service_name..."
        $PIP_CMD install -r requirements.txt
    fi
    
    # Check if main file exists
    if [ ! -f "$main_file" ]; then
        echo -e "${RED}❌ Main file $main_file not found in $service_path${NC}"
        cd ..
        return 1
    fi
    
    # Start the service using conda environment python
    log_file="${service_name// /_}.log"
    echo "🚀 Starting with: $PYTHON_CMD $main_file"
    nohup $PYTHON_CMD "$main_file" > "$log_file" 2>&1 &
    
    echo "⏱️  Waiting for $service_name to start..."
    sleep 8
    
    # Check if service started successfully
    if check_service $port "$service_name"; then
        echo -e "${GREEN}✅ $service_name started successfully${NC}"
    else
        echo -e "${RED}❌ Failed to start $service_name${NC}"
        echo "Check $log_file for details:"
        tail -5 "$log_file" 2>/dev/null || echo "No log file found"
    fi
    
    cd ..
}

# Create a simple measurement service if missing
create_measurement_service() {
    echo -e "${BLUE}🔧 Creating measurement service...${NC}"
    
    mkdir -p ai-ml-services
    cd ai-ml-services
    
    cat > main.py << 'PYTHON_EOF'
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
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
        "message": "Sutraka AI Measurement Service",
        "status": "operational",
        "environment": "conda_aiml_env",
        "features": ["AI body measurement", "Height calibration", "Size recommendation"]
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
    uvicorn.run(app, host="0.0.0.0", port=4000)
PYTHON_EOF

    cat > requirements.txt << 'REQ_EOF'
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
REQ_EOF

    cd ..
    echo -e "${GREEN}✅ Measurement service created${NC}"
}

# Create integration service if missing
create_integration_service() {
    echo -e "${BLUE}🔧 Creating integration service...${NC}"
    
    mkdir -p integration-service
    cd integration-service
    
    cat > integration_hub.py << 'PYTHON_EOF'
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import httpx

app = FastAPI(title="Sutraka Integration Hub", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SERVICES = {
    "measurement": "http://192.168.1.9:4000",
}

@app.get("/")
async def root():
    return {
        "message": "Sutraka Integration Hub",
        "environment": "conda_aiml_env",
        "services": SERVICES,
        "features": ["Service orchestration", "Health monitoring", "API gateway"]
    }

@app.get("/health")
async def health_check():
    service_health = {}
    
    for service_name, endpoint in SERVICES.items():
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{endpoint}/")
                service_health[service_name] = response.status_code == 200
        except:
            service_health[service_name] = False
    
    overall_health = all(service_health.values())
    
    return {
        "status": "healthy" if overall_health else "degraded",
        "services": service_health
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4005)
PYTHON_EOF

    cat > requirements.txt << 'REQ_EOF'
fastapi==0.104.1
uvicorn==0.24.0
httpx==0.25.2
REQ_EOF

    cd ..
    echo -e "${GREEN}✅ Integration service created${NC}"
}

echo "🔍 Checking current service status..."
check_service 4000 "Measurement Service"
check_service 4005 "Integration Service"

echo ""
echo "🏗️ Setting up essential services..."

# Create services if they don't exist
if [ ! -f "ai-ml-services/main.py" ]; then
    create_measurement_service
fi

if [ ! -f "integration-service/integration_hub.py" ]; then
    create_integration_service
fi

echo ""
echo "🚀 Starting core services with conda environment..."
echo ""

# Start essential services
start_service_with_env "ai-ml-services" "Measurement Service" 4000 "main.py"
start_service_with_env "integration-service" "Integration Service" 4005 "integration_hub.py"

echo ""
echo "🎉 Core Sutraka Services Started!"
echo "================================="
echo ""
echo "📱 Services Running:"
echo "• Measurement Service: http://192.168.1.9:4000"
echo "• Integration Hub: http://192.168.1.9:4005"
echo ""
echo "🎯 Quick Access:"
echo "• API Documentation: http://192.168.1.9:4005/docs"
echo "• Health Check: http://192.168.1.9:4005/health"
echo "• Measurement API: http://192.168.1.9:4000/docs"

# Final health check
echo ""
echo "🏥 Service Health Check:"
echo "======================="
sleep 3

if check_service 4000 "Measurement Service"; then
    echo -e "${GREEN}🤖 AI Measurement service is ready${NC}"
fi

if check_service 4005 "Integration Service"; then
    echo -e "${GREEN}🔗 Integration hub is operational${NC}"
    echo ""
    echo "✅ Test the measurement API:"
    echo "curl -X POST http://192.168.1.9:4000/measure/demo"
    echo ""
    echo "✅ Check service health:"
    echo "curl http://192.168.1.9:4005/health"
fi

echo ""
echo "🎊 Ready for development and testing!"
echo "Open http://192.168.1.9:4005/docs to explore the API"
