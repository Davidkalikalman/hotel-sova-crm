# Krayin CRM - Docker Setup for Hotel Reception Email Automation

## 🎯 Overview

This Docker setup provides a complete Krayin CRM environment for Hotel Sova's email automation system. It includes:
- **Krayin CRM** - Customer relationship management system
- **MySQL 8.0** - Database
- **Nginx** - Web server
- **PHPMyAdmin** - Database management interface

## 📋 Prerequisites

### Windows:
1. **Docker Desktop for Windows** - [Download here](https://www.docker.com/products/docker-desktop)
   - Requires Windows 10/11 Pro, Enterprise, or Education
   - Enable WSL 2 backend (Docker will prompt you)

### Linux (for production):
1. **Docker Engine** - [Install guide](https://docs.docker.com/engine/install/)
2. **Docker Compose** - Usually included with Docker Engine

## 🚀 Quick Start (Windows)

### Step 1: Install Docker Desktop
1. Download Docker Desktop from https://www.docker.com/products/docker-desktop
2. Run installer and restart your computer
3. Start Docker Desktop
4. Wait for "Docker Desktop is running" notification

### Step 2: Start Krayin CRM
Open PowerShell or CMD in this folder and run:

```bash
.\start.bat
```

Or on Linux/Mac:
```bash
chmod +x start.sh
./start.sh
```

### Step 3: Access the System
- **Krayin CRM**: http://localhost:8080
- **Admin Panel**: http://localhost:8080/admin/login
  - Email: `admin@example.com`
  - Password: `admin123`
- **PHPMyAdmin**: http://localhost:8081
  - Username: `krayin`
  - Password: *(value of `DB_PASSWORD` from your `.env`)*

## 🗂️ Project Structure

```
krayin-hotel-crm/
├── docker-compose.yml      # Docker services configuration
├── Dockerfile              # PHP container configuration
├── docker/
│   └── nginx/
│       └── nginx.conf      # Nginx web server config
├── start.sh                # Linux/Mac startup script
├── start.bat               # Windows startup script
└── .env                    # Environment configuration
```

## 🔧 Configuration

### Environment Variables (.env)

Key settings for Hotel Sova:
```env
APP_URL=http://localhost:8080
APP_TIMEZONE=Europe/Bratislava
APP_LOCALE=sk
APP_CURRENCY=EUR

DB_HOST=mysql
DB_DATABASE=krayin
DB_USERNAME=krayin
DB_PASSWORD=your_db_password
```

### Email Configuration (to be configured later)
```env
MAIL_MAILER=smtp
MAIL_HOST=your-smtp-host
MAIL_PORT=587
MAIL_USERNAME=your-email
MAIL_PASSWORD=your-password
MAIL_ENCRYPTION=tls
MAIL_FROM_ADDRESS=frontdesk@your-hotel.com
```

## 🐳 Docker Commands

### Start containers:
```bash
docker-compose up -d
```

### Stop containers:
```bash
docker-compose down
```

### View logs:
```bash
docker-compose logs -f
```

### Restart containers:
```bash
docker-compose restart
```

### Access PHP container shell:
```bash
docker-compose exec krayin bash
```

### Run Artisan commands:
```bash
docker-compose exec krayin php artisan [command]
```

## 📊 Database Access

### Via PHPMyAdmin:
- URL: http://localhost:8081
- Server: `mysql`
- Username: `krayin`
- Password: *(value of `DB_PASSWORD` from your `.env`)*

### Via MySQL CLI:
```bash
docker-compose exec mysql mysql -u krayin -p krayin
```

## 🔄 Migration to Linux Production

This Docker setup is **production-ready** and can be deployed to Linux with minimal changes:

### 1. Copy files to Linux server:
```bash
scp -r krayin-hotel-crm/ user@your-server:/opt/
```

### 2. Update .env for production:
```env
APP_ENV=production
APP_DEBUG=false
APP_URL=https://your-domain.com
```

### 3. Start on Linux:
```bash
cd /opt/krayin-hotel-crm
./start.sh
```

### 4. Set up reverse proxy (Nginx on host):
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📧 Email Import Plan

After Krayin is running, we'll import your email data:

1. **Parse emails** from:
   - 124 .eml files (megaubytovanie/)
   - 3 .mbox archives (Sent.mbox, Sent2.mbox, 3Sent.mbox)

2. **Extract data**:
   - Guest contacts (name, email, language)
   - Inquiry types (price, booking, availability)
   - Email threads and conversations

3. **Import to Krayin**:
   - Contacts → Guest database
   - Leads → Inquiries
   - Activities → Email history
   - Templates → Response templates

## 🛠️ Troubleshooting

### Port already in use:
If ports 8080, 3306, or 8081 are already in use, edit `docker-compose.yml`:
```yaml
ports:
  - "8090:80"  # Change 8080 to 8090
```

### Permission denied:
On Linux, you may need to run with sudo:
```bash
sudo ./start.sh
```

### Container won't start:
Check logs:
```bash
docker-compose logs krayin
docker-compose logs mysql
```

### Reset everything:
```bash
docker-compose down -v  # Remove containers and volumes
docker-compose up -d    # Start fresh
```

## 📞 Support

For Hotel Sova specific customizations, refer to:
- Email templates: `../email_analysis/Hotel_Sova_Bot_Response_Templates.md`
- Tone analysis: `../email_analysis/Hotel_Sova_Email_Tone_Analysis_Report.md`

## 🔒 Security Notes

**Before production:**
1. Change default admin password
2. Change database passwords in `.env` and `docker-compose.yml`
3. Enable HTTPS with SSL certificate
4. Set `APP_DEBUG=false` in `.env`
5. Restrict PHPMyAdmin access or disable it

## 📝 Next Steps

1. ✅ Install Docker Desktop
2. ✅ Run `start.bat`
3. ✅ Access http://localhost:8080
4. ✅ Login to admin panel
5. ⏳ Import email data (coming next)
6. ⏳ Configure email automation
7. ⏳ Train AI response system
