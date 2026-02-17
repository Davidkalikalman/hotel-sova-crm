# 🏨 Hotel Sova - Email Automation System Installation Guide

## Overview
This guide will help you set up Krayin CRM for automated hotel reception email responses using Docker.

---

## 📋 Step 1: Install Docker Desktop (Windows)

### Download Docker Desktop:
1. Visit: https://www.docker.com/products/docker-desktop
2. Click "Download for Windows"
3. Run the installer (requires restart)
4. After restart, launch Docker Desktop
5. Wait for "Docker Desktop is running" message

### Verify Installation:
Open PowerShell and run:
```powershell
docker --version
docker-compose --version
```

You should see version numbers like:
```
Docker version 24.0.x
Docker Compose version v2.x.x
```

---

## 🚀 Step 2: Start Krayin CRM

### Navigate to Project Folder:
```powershell
cd "c:\Users\david\OneDrive\DKK záloha\kodime\Automatizacia_recepcia\krayin-hotel-crm"
```

### Run Startup Script:
```powershell
.\start.bat
```

This will:
- ✅ Start MySQL database
- ✅ Start PHP/Krayin application
- ✅ Start Nginx web server
- ✅ Start PHPMyAdmin
- ✅ Install dependencies
- ✅ Set up database

**Wait time**: ~5-10 minutes for first run

---

## 🌐 Step 3: Access Krayin CRM

### Main Application:
- **URL**: http://localhost:8080
- **Admin Panel**: http://localhost:8080/admin/login

### Default Login:
```
Email: admin@example.com
Password: admin123
```

### Database Management (PHPMyAdmin):
- **URL**: http://localhost:8081
- **Username**: krayin
- **Password**: *(value of `DB_PASSWORD` from your `.env`)*

---

## 📧 Step 4: Import Your Email Data

### Your Email Dataset:
- ✅ 124 .eml files (megaubytovanie/)
- ✅ 3 .mbox archives (~23MB)
- ✅ 288 analyzed guest communications
- ✅ Response templates already created

### Import Process (Next Steps):
We'll create a Python script to:
1. Parse .eml and .mbox files
2. Extract guest data (names, emails, languages)
3. Categorize inquiries (price, booking, availability)
4. Import to Krayin as:
   - **Contacts** → Guest database
   - **Leads** → Inquiries
   - **Activities** → Email threads
   - **Templates** → Response templates

---

## 🔧 Configuration for Hotel Sova

### Timezone & Currency (Already Set):
```
Timezone: Europe/Bratislava
Language: Slovak (sk)
Currency: EUR
```

### Email Configuration (To Configure Later):
You'll need to add your email settings:
```env
MAIL_HOST=smtp.your-provider.com
MAIL_USERNAME=frontdesk@your-hotel.com
MAIL_PASSWORD=your-password
MAIL_FROM_ADDRESS=frontdesk@your-hotel.com
```

---

## 📊 Useful Docker Commands

### View Running Containers:
```powershell
docker-compose ps
```

### Stop Krayin CRM:
```powershell
docker-compose down
```

### Restart Krayin CRM:
```powershell
docker-compose restart
```

### View Logs:
```powershell
docker-compose logs -f krayin
docker-compose logs -f mysql
```

### Access Container Shell:
```powershell
docker-compose exec krayin bash
```

---

## 🐧 Migration to Linux (Production)

### When Ready for Production:

1. **Copy project to Linux server:**
   ```bash
   scp -r krayin-hotel-crm/ user@server:/opt/
   ```

2. **Install Docker on Linux:**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   ```

3. **Start on Linux:**
   ```bash
   cd /opt/krayin-hotel-crm
   chmod +x start.sh
   ./start.sh
   ```

4. **Configure domain & SSL:**
   - Point domain to server IP
   - Use Nginx reverse proxy
   - Add Let's Encrypt SSL certificate

---

## 🎯 Next Steps After Installation

1. ✅ Install Docker Desktop
2. ✅ Run `start.bat`
3. ✅ Login to admin panel
4. ⏳ **Build email parser** (Python script)
5. ⏳ **Import 288 emails** into Krayin
6. ⏳ **Set up email templates** (from your analysis)
7. ⏳ **Configure AI automation** (OpenAI/Claude API)
8. ⏳ **Test automated responses**
9. ⏳ **Deploy to Linux production**

---

## 🆘 Troubleshooting

### Docker Desktop won't start:
- Enable virtualization in BIOS
- Enable WSL 2 feature in Windows
- Restart computer

### Port 8080 already in use:
Edit `docker-compose.yml`:
```yaml
nginx:
  ports:
    - "8090:80"  # Change to different port
```

### MySQL connection failed:
```powershell
# Check if MySQL is running
docker-compose ps

# Restart MySQL
docker-compose restart mysql
```

### Need to reset everything:
```powershell
docker-compose down -v
docker-compose up -d
```

---

## 📁 Project Structure

```
Automatizacia_recepcia/
├── krayin-hotel-crm/           # Krayin CRM (Docker)
│   ├── docker-compose.yml      # Docker services
│   ├── Dockerfile              # PHP container
│   ├── start.bat               # Windows startup
│   ├── start.sh                # Linux startup
│   ├── .env                    # Configuration
│   └── README-DOCKER.md        # Docker docs
│
├── megaubytovanie/             # 124 .eml files
├── *.mbox                      # Email archives
└── email_analysis/             # Your analysis
    ├── Hotel_Sova_Bot_Response_Templates.md
    └── Hotel_Sova_Email_Tone_Analysis_Report.md
```

---

## 📞 Support & Documentation

- **Krayin Docs**: https://devdocs.krayincrm.com
- **Docker Docs**: https://docs.docker.com
- **Your Email Analysis**: `email_analysis/` folder

---

## 🔒 Security Checklist (Before Production)

- [ ] Change admin password
- [ ] Change database passwords
- [ ] Enable HTTPS/SSL
- [ ] Set `APP_DEBUG=false`
- [ ] Restrict PHPMyAdmin access
- [ ] Configure firewall rules
- [ ] Set up regular backups

---

**Ready to start?** Run `.\start.bat` in the krayin-hotel-crm folder!
