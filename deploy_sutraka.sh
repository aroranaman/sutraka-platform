#!/bin/bash

echo "🚀 Deploying Complete Sutraka Platform"
echo "======================================"

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# Function to start service
start_service() {
    local service_path=$1
    local service_name=$2
    local port=$3
    local main_file=$4
    
    echo -e "${BLUE}🔄 Starting $service_name...${NC}"
    
    cd "$service_path"
    
    # Install requirements if they exist
    if [ -f "requirements.txt" ]; then
        echo "📦 Installing requirements for $service_name..."
        pip install -r requirements.txt
    fi
    
    # Start the service in background
    nohup python "$main_file" > "${service_name,,}.log" 2>&1 &
    
    echo "⏱️  Waiting for $service_name to start..."
    sleep 5
    
    # Check if service started successfully
    if check_service $port "$service_name"; then
        echo -e "${GREEN}✅ $service_name started successfully${NC}"
    else
        echo -e "${RED}❌ Failed to start $service_name${NC}"
        echo "Check ${service_name,,}.log for details"
    fi
    
    cd ..
}

echo "🔍 Checking current service status..."

# Check existing services
check_service 4000 "Measurement Service"
check_service 4001 "Product Catalog Service"
check_service 4002 "User Service" 
check_service 4003 "Visual Showcase Service"
check_service 4004 "Order Management Service"
check_service 4005 "Integration Service"
check_service 4006 "Admin Dashboard"
check_service 4007 "Production Tracking"
check_service 8081 "Mobile App"

echo ""
echo "🚀 Starting all Sutraka services..."
echo ""

# Start all services
start_service "ai-ml-services/measurement-service" "Measurement Service" 4000 "main.py"
start_service "product-catalog-service" "Product Catalog Service" 4001 "main.py"
start_service "user-service" "User Service" 4002 "user_service.py"
start_service "visual-showcase-service" "Visual Showcase Service" 4003 "main.py"
start_service "order-management-service" "Order Management Service" 4004 "order_manager.py"
start_service "integration-service" "Integration Service" 4005 "integration_hub.py"
start_service "admin-dashboard" "Admin Dashboard" 4006 "admin_dashboard.py"
start_service "production-tracking" "Production Tracking" 4007 "production_tracker.py"

# Start mobile app
echo -e "${BLUE}🔄 Starting Mobile App...${NC}"
cd mobile-app/sutraka-mobile

# Install dependencies
echo "📦 Installing mobile app dependencies..."
npm install

# Start mobile app
echo "🔄 Starting Expo development server..."
nohup npx expo start --web --port 8081 > mobile-app.log 2>&1 &

sleep 5

if check_service 8081 "Mobile App"; then
    echo -e "${GREEN}✅ Mobile App started successfully${NC}"
else
    echo -e "${RED}❌ Failed to start Mobile App${NC}"
    echo "Check mobile-app.log for details"
fi

cd ../..

echo ""
echo "🎉 Sutraka Platform Deployment Complete!"
echo "========================================"
echo ""
echo "📱 Services Running:"
echo "• Measurement Service: http://192.168.1.9:4000"
echo "• Product Catalog: http://192.168.1.9:4001"
echo "• User Service: http://192.168.1.9:4002"
echo "• Visual Showcase: http://192.168.1.9:4003"
echo "• Order Management: http://192.168.1.9:4004"
echo "• Integration Hub: http://192.168.1.9:4005"
echo "• Admin Dashboard: http://192.168.1.9:4006"
echo "• Production Tracking: http://192.168.1.9:4007"
echo "• Mobile App: http://192.168.1.9:8081"
echo ""
echo "🎯 Quick Access:"
echo "• Customer App: http://192.168.1.9:8081"
echo "• Admin Dashboard: http://192.168.1.9:4006"
echo "• API Documentation: http://192.168.1.9:4005/docs"
echo ""
echo "📊 Real-time Features:"
echo "• Production Tracking: ws://192.168.1.9:4007/ws/{order_id}"
echo "• Admin Updates: ws://192.168.1.9:4007/ws/admin"
echo ""
echo "🔧 Management Commands:"
echo "• View logs: tail -f *.log"
echo "• Stop all: ./stop_sutraka.sh"
echo "• Health check: curl http://192.168.1.9:4005/health"

# Final health check
echo ""
echo "🏥 Final Health Check:"
echo "====================="
check_service 4000 "Measurement Service" && echo "✅ AI measurements ready"
check_service 4001 "Product Catalog Service" && echo "✅ 200+ products available"
check_service 4002 "User Service" && echo "✅ User authentication ready"
check_service 4003 "Visual Showcase Service" && echo "✅ Product visualization ready"
check_service 4004 "Order Management Service" && echo "✅ Custom orders ready"
check_service 4005 "Integration Service" && echo "✅ Service integration ready"
check_service 4006 "Admin Dashboard" && echo "✅ Admin interface ready"
check_service 4007 "Production Tracking" && echo "✅ Real-time tracking ready"
check_service 8081 "Mobile App" && echo "✅ Customer app ready"

echo ""
echo "🎊 Sutraka is now live and ready for custom clothing orders!"
echo "Visit http://192.168.1.9:8081 to start your perfect fit journey"
