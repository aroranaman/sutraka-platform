#!/bin/bash

echo "🛑 Stopping Sutraka Platform Services"
echo "===================================="

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Function to stop service by port
stop_service_by_port() {
    local port=$1
    local service_name=$2
    
    echo -e "${YELLOW}🔄 Stopping $service_name (port $port)...${NC}"
    
    # Find and kill processes on the port
    local pids=$(lsof -ti:$port)
    
    if [ -n "$pids" ]; then
        echo "Found PIDs: $pids"
        kill $pids
        sleep 2
        
        # Force kill if still running
        local remaining_pids=$(lsof -ti:$port)
        if [ -n "$remaining_pids" ]; then
            echo "Force killing remaining processes..."
            kill -9 $remaining_pids
        fi
        
        echo -e "${GREEN}✅ $service_name stopped${NC}"
    else
        echo -e "${YELLOW}⚠️  $service_name was not running${NC}"
    fi
}

# Stop all services
stop_service_by_port 4000 "Measurement Service"
stop_service_by_port 4001 "Product Catalog Service"
stop_service_by_port 4002 "User Service"
stop_service_by_port 4003 "Visual Showcase Service"
stop_service_by_port 4004 "Order Management Service"
stop_service_by_port 4005 "Integration Service"
stop_service_by_port 4006 "Admin Dashboard"
stop_service_by_port 4007 "Production Tracking"
stop_service_by_port 8081 "Mobile App"

# Clean up log files
echo ""
echo "🧹 Cleaning up log files..."
rm -f *.log
rm -f mobile-app/sutraka-mobile/*.log

echo ""
echo -e "${GREEN}✅ All Sutraka services stopped successfully${NC}"
echo "Ready for restart or maintenance"
