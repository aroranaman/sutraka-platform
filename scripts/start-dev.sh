#!/bin/bash
echo "🎯 Starting Sutraka application services..."

# Check if we're in the container
if [ ! -f "/.dockerenv" ]; then
    echo "❌ This script should be run inside the devcontainer"
    echo "Use: docker exec -it sutraka_dev_container bash"
    exit 1
fi

# Install dependencies if not already installed
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    pnpm install
fi

# Start all services
echo "🚀 Starting all development services..."
pnpm dev
