#!/bin/bash
echo "🚀 Starting Sutraka development infrastructure..."

# Start all Docker services
docker compose -f infrastructure/docker-compose.dev.yml up -d

echo "⏳ Waiting for services to be ready..."
sleep 10

echo "✅ Infrastructure ready!"
echo ""
echo "Next steps:"
echo "1. Open VS Code and connect to the devcontainer"
echo "2. Run: pnpm install"
echo "3. Run: pnpm dev"
echo ""
echo "🌐 Available services:"
echo "- PostgreSQL: localhost:5432"
echo "- Redis: localhost:6379"
echo "- MinIO: localhost:9001"
echo "- pgAdmin: localhost:8080"
