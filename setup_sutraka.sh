#!/bin/bash

echo "🎯 Sutraka Platform Initial Setup"
echo "=================================="

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔧 Setting up Sutraka platform requirements...${NC}"

# Check Python
if command -v python3 &> /dev/null; then
    echo -e "${GREEN}✅ Python3 found${NC}"
else
    echo -e "${RED}❌ Python3 not found. Please install Python3${NC}"
    exit 1
fi

# Check Node.js
if command -v node &> /dev/null; then
    echo -e "${GREEN}✅ Node.js found${NC}"
else
    echo -e "${RED}❌ Node.js not found. Please install Node.js${NC}"
    exit 1
fi

# Check pip
if command -v pip &> /dev/null || command -v pip3 &> /dev/null; then
    echo -e "${GREEN}✅ pip found${NC}"
else
    echo -e "${RED}❌ pip not found. Please install pip${NC}"
    exit 1
fi

# Install global Python packages
echo -e "${BLUE}📦 Installing global Python packages...${NC}"
pip install fastapi uvicorn httpx sqlite3 websockets

# Setup each service
services=(
    "ai-ml-services/measurement-service"
    "product-catalog-service"
    "user-service"
    "visual-showcase-service"
    "order-management-service"
    "integration-service"
    "admin-dashboard"
    "production-tracking"
)

for service in "${services[@]}"; do
    if [ -d "$service" ]; then
        echo -e "${BLUE}🔧 Setting up $service...${NC}"
        cd "$service"
        
        if [ -f "requirements.txt" ]; then
            pip install -r requirements.txt
            echo -e "${GREEN}✅ $service dependencies installed${NC}"
        fi
        
        cd - > /dev/null
    fi
done

# Setup mobile app
if [ -d "mobile-app/sutraka-mobile" ]; then
    echo -e "${BLUE}📱 Setting up mobile app...${NC}"
    cd mobile-app/sutraka-mobile
    
    # Install Expo CLI if not present
    if ! command -v expo &> /dev/null; then
        echo "Installing Expo CLI..."
        npm install -g @expo/cli
    fi
    
    # Install dependencies
    npm install
    echo -e "${GREEN}✅ Mobile app dependencies installed${NC}"
    
    cd ../..
fi

# Make scripts executable
chmod +x deploy_sutraka.sh
chmod +x stop_sutraka.sh
chmod +x check_health.sh

# Create initial databases
echo -e "${BLUE}🗄️  Initializing databases...${NC}"
python3 -c "
import sqlite3
import os

databases = [
    'ai-ml-services/measurement-service/measurements.db',
    'user-service/sutraka_users.db',
    'order-management-service/orders.db',
    'production-tracking/production_tracking.db'
]

for db_path in databases:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute('SELECT 1')  # Test connection
    conn.close()
    print(f'✅ Database initialized: {db_path}')
"

echo ""
echo -e "${GREEN}🎉 Sutraka Platform Setup Complete!${NC}"
echo ""
echo "�� Next steps:"
echo "1. Run: ./deploy_sutraka.sh (to start all services)"
echo "2. Run: ./check_health.sh (to verify everything is working)"
echo "3. Visit: http://192.168.1.9:8081 (to use the app)"
echo ""
echo "🛠️  Management commands:"
echo "• ./deploy_sutraka.sh - Start all services"
echo "• ./stop_sutraka.sh - Stop all services"
echo "• ./check_health.sh - Health check"
