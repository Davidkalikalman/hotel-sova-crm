#!/bin/bash

echo "🚀 Starting Krayin CRM Hotel Reception System..."
echo "================================================="

# Start Docker containers
echo "📦 Starting Docker containers..."
docker-compose up -d

# Wait for MySQL to be ready
echo "⏳ Waiting for MySQL to be ready..."
sleep 10

# Install dependencies if vendor folder doesn't exist
if [ ! -d "vendor" ]; then
    echo "📥 Installing PHP dependencies..."
    docker-compose exec krayin composer install
fi

# Generate application key if not set
echo "🔑 Generating application key..."
docker-compose exec krayin php artisan key:generate

# Run migrations and seed database
echo "🗄️  Setting up database..."
docker-compose exec krayin php artisan krayin-crm:install

echo ""
echo "✅ Krayin CRM is ready!"
echo "================================================="
echo "🌐 Access the application at: http://localhost:8080"
echo "👤 Admin Login: http://localhost:8080/admin/login"
echo "   Email: admin@example.com"
echo "   Password: admin123"
echo ""
echo "🗄️  PHPMyAdmin: http://localhost:8081"
echo "   Username: krayin"
echo "   Password: krayin123"
echo ""
echo "📊 To view logs: docker-compose logs -f"
echo "🛑 To stop: docker-compose down"
echo "================================================="
