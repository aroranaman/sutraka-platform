#!/bin/bash

echo "🏥 Sutraka Platform Health Check"
echo "==============================="

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Function to check service health
check_service_health() {
    local port=$1
    local service_name=$2
    local endpoint=${3:-"/"}
    
    echo -e "${BLUE}🔍 Checking $service_name...${NC}"
    
    # Check if port is listening
    if ! lsof -ti:$port >/dev/null 2>&1; then
        echo -e "${RED}❌ $service_name: Port $port not listening${NC}"
        return 1
    fi
    
    # Check HTTP endpoint
    local url="http://192.168.1.9:$port$endpoint"
    local response=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "$url" 2>/dev/null)
    
    if [ "$response" = "200" ]; then
        echo -e "${GREEN}✅ $service_name: Healthy (HTTP $response)${NC}"
        return 0
    else
        echo -e "${YELLOW}⚠️  $service_name: Running but HTTP $response${NC}"
        return 1
    fi
}

# Check all services
echo "Checking core services..."
check_service_health 4000 "Measurement Service"
check_service_health 4001 "Product Catalog Service"
check_service_health 4002 "User Service"
check_service_health 4003 "Visual Showcase Service"
check_service_health 4005 "Integration Service"
check_service_health 4006 "Admin Dashboard"
check_service_health 4007 "Production Tracking"

echo ""
echo "Checking web applications..."
if lsof -ti:8081 >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Mobile App: Running on port 8081${NC}"
else
    echo -e "${RED}❌ Mobile App: Not running${NC}"
fi

echo ""
echo "🔗 Service Integration Check..."

# Test service integration
integration_response=$(curl -s "http://192.168.1.9:4005/health" --max-time 10)

if echo "$integration_response" | grep -q "healthy"; then
    echo -e "${GREEN}✅ Service Integration: All systems operational${NC}"
else
    echo -e "${YELLOW}⚠️  Service Integration: Some issues detected${NC}"
fi

echo ""
echo "📊 Quick Stats:"
echo "• Total services: 8"
echo "• Web applications: 1"
echo "• Database files: Multiple SQLite DBs"
echo "• Real-time features: WebSocket enabled"

echo ""
echo "🎯 Access Points:"
echo "• Customer App: http://192.168.1.9:8081"
echo "• Admin Dashboard: http://192.168.1.9:4006" 
echo "• API Docs: http://192.168.1.9:4005/docs"
echo "• Health Status: http://192.168.1.9:4005/health"
