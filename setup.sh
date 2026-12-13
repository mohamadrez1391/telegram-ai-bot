#!/bin/bash
# Telegram AI Bot - Setup Script

set -e

echo "Setting up Telegram AI Bot..."

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "Docker is required but not installed. Aborting." >&2; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "Docker Compose is required but not installed. Aborting." >&2; exit 1; }

# Create .env if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env from .env.example"
    echo "Please edit .env with your API keys and settings"
fi

# Start services
echo "Starting services..."
docker-compose up -d

# Wait for database
echo "Waiting for database..."
sleep 5

# Run migrations
echo "Running migrations..."
docker-compose exec backend python manage.py migrate

# Seed database
echo "Seeding database..."
docker-compose exec backend python manage.py seed_db

# Create superuser
echo "Creating superuser..."
docker-compose exec backend python manage.py createsuperuser --noinput || true

echo ""
echo "Setup complete!"
echo ""
echo "Services:"
echo "  - Backend API: http://localhost:8000/api/v1/"
echo "  - API Docs: http://localhost:8000/api/docs/"
echo "  - Admin: http://localhost:8000/admin/"
echo "  - Frontend: http://localhost:3000"
echo ""
echo "Bot is running in the 'bot' container."
echo ""
echo "Use 'docker-compose logs -f bot' to see bot logs."
