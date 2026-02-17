@echo off
echo ========================================
echo  Starting Krayin CRM Hotel Reception
echo ========================================
echo.

echo [1/5] Starting Docker containers...
docker-compose up -d

echo.
echo [2/5] Waiting for MySQL to be ready...
timeout /t 15 /nobreak > nul

echo.
echo [3/5] Installing PHP dependencies...
docker-compose exec krayin composer install --no-interaction

echo.
echo [4/5] Generating application key...
docker-compose exec krayin php artisan key:generate --force

echo.
echo [5/5] Setting up database...
docker-compose exec krayin php artisan krayin-crm:install

echo.
echo ========================================
echo  Krayin CRM is ready!
echo ========================================
echo.
echo Access the application at:
echo   http://localhost:8080
echo.
echo Admin Login:
echo   URL: http://localhost:8080/admin/login
echo   Email: admin@example.com
echo   Password: admin123
echo.
echo PHPMyAdmin (Database):
echo   URL: http://localhost:8081
echo   Username: krayin
echo   Password: krayin123
echo.
echo ========================================
echo.
echo To stop: docker-compose down
echo To view logs: docker-compose logs -f
echo.
pause
