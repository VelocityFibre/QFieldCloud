# 🔑 QField Cloud VPS Access Guide for Hein

Quick reference for connecting and exploring the QField Cloud setup.

**Created:** 2025-10-29
**For:** Hein (hein@velocityfibre.co.za)

---

## 📋 SSH Connection Details

### **Quick Connect:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

**Alternative (using hostname):**
```bash
ssh -i ~/.ssh/qfield_vps root@srv1083126.hstgr.cloud
```

---

## 🔐 SSH Key Setup

### **Option 1: Use Existing Key (Quick)**

The private key is saved at:
```
/home/louisdup/VF/vps/hostinger/qfield/config/qfield_vps.key
```

**To use it:**
```bash
# Copy to your SSH directory
cp /home/louisdup/VF/vps/hostinger/qfield/config/qfield_vps.key ~/.ssh/qfield_vps
chmod 600 ~/.ssh/qfield_vps

# Connect
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

---

### **Option 2: Create Your Own Key (Recommended - More Secure)**

```bash
# 1. Generate your own SSH key
ssh-keygen -t ed25519 -f ~/.ssh/qfield_vps_hein -C "hein@velocityfibre.co.za"

# 2. Show your public key
cat ~/.ssh/qfield_vps_hein.pub

# 3. Ask Louis to add your public key to the VPS
# (Louis runs: ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "echo 'YOUR_PUBLIC_KEY' >> /root/.ssh/authorized_keys")

# 4. Connect with your own key
ssh -i ~/.ssh/qfield_vps_hein root@72.61.166.168
```

---

## 🗺️ Server Information

| Item | Value |
|------|-------|
| **Hostname** | srv1083126.hstgr.cloud |
| **IPv4** | 72.61.166.168 |
| **IPv6** | 2a02:4780:28:51a9::1 |
| **OS** | Ubuntu 24.04 LTS |
| **Provider** | Hostinger VPS |
| **Location** | Europe |
| **CPU** | 2 cores (AMD EPYC 7543P) |
| **RAM** | 8 GB |
| **Disk** | 96 GB (14% used) |

---

## 📂 Important Directories Once Connected

### **QField Cloud Installation:**
```bash
cd /opt/qfieldcloud
```

**Directory structure:**
```
/opt/qfieldcloud/
├── .env                              # Environment variables (⚠️ PASSWORDS!)
├── docker-compose.yml                # Main Docker config
├── docker-compose.override.prod.yml  # Production overrides
├── backup.sh                         # Automated backup script
├── backups/                          # Local backups (7 days retention)
│
├── docker-app/                       # Django application code
│   └── qfieldcloud/
│       ├── core/                     # Core models (User, Project)
│       ├── authentication/           # Login, tokens, API auth
│       ├── subscription/             # Subscription/billing models
│       ├── filestorage/              # MinIO S3 integration
│       └── [ADD CUSTOM APPS HERE]    # 👈 Your custom Django apps go here
│
├── conf/
│   └── nginx/
│       ├── certs/                    # Let's Encrypt SSL certificates
│       └── config.d/
│           └── staticfiles.conf      # Nginx static files config
│
├── docker-qgis/                      # QGIS processing container
│
└── scripts/                          # Utility scripts
    └── init_letsencrypt.sh          # SSL certificate setup
```

---

## 🛠️ Essential Commands

### **Check Service Status:**
```bash
cd /opt/qfieldcloud
docker compose ps
```

**Expected output:**
```
NAME                           STATUS          PORTS
qfieldcloud-app-1              Up             8000/tcp
qfieldcloud-db-1               Up             0.0.0.0:5433->5432/tcp
qfieldcloud-nginx-1            Up             0.0.0.0:80->80/tcp, 0.0.0.0:443->443/tcp
qfieldcloud-minio-1            Up (healthy)   0.0.0.0:8009->9000/tcp
qfieldcloud-worker_wrapper-1   Up
qfieldcloud-worker_wrapper-2   Up
...
```

---

### **View Application Logs:**

```bash
# Live logs (all services) - Press Ctrl+C to exit
docker compose logs -f

# Just the Django app
docker compose logs -f app

# Last 100 lines of app logs
docker compose logs --tail 100 app

# Specific service
docker compose logs nginx
docker compose logs db
docker compose logs minio
```

---

### **Access Django Shell:**

```bash
docker compose exec app python manage.py shell
```

**Useful Django shell commands:**
```python
# List all users
from qfieldcloud.core.models import User
users = User.objects.all().values('username', 'email', 'is_superuser')
for u in users:
    print(u)

# List all projects
from qfieldcloud.core.models import Project
projects = Project.objects.all().values('name', 'owner__username', 'created_at', 'status')
for p in projects:
    print(p)

# Count total projects
Project.objects.count()

# Get specific user
user = User.objects.get(username='Hein')
print(f"User: {user.username}, Email: {user.email}, Superuser: {user.is_superuser}")

# Get user's projects
my_projects = Project.objects.filter(owner=user)
print(f"You have {my_projects.count()} projects")

# Check database connection
from django.db import connection
cursor = connection.cursor()
cursor.execute("SELECT COUNT(*) FROM core_project")
print(f"Total projects in DB: {cursor.fetchone()[0]}")

# Exit shell
exit()
```

---

### **Access PostgreSQL Database:**

```bash
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db
```

**Useful SQL queries:**
```sql
-- List all tables
\dt

-- Count users
SELECT COUNT(*) FROM core_user;

-- Count projects
SELECT COUNT(*) FROM core_project;

-- See recent projects
SELECT name, created_at, status FROM core_project ORDER BY created_at DESC LIMIT 10;

-- See all users
SELECT username, email, is_superuser, is_active FROM core_user;

-- Check database size
SELECT pg_database.datname, pg_size_pretty(pg_database_size(pg_database.datname)) AS size
FROM pg_database;

-- Exit PostgreSQL
\q
```

---

### **Restart Services:**

```bash
# Restart everything
docker compose restart

# Restart just the Django app
docker compose restart app

# Restart app and workers
docker compose restart app worker_wrapper

# Restart nginx (for config changes)
docker compose restart nginx

# Full restart (stops and starts all containers)
docker compose down
docker compose up -d
```

---

### **View Environment Variables:**

```bash
cat /opt/qfieldcloud/.env
```

**⚠️ WARNING: Contains passwords and API keys!**

Key variables:
- `QFIELDCLOUD_HOST` - Server hostname
- `SECRET_KEY` - Django secret key
- `POSTGRES_USER/PASSWORD` - Database credentials
- `DJANGO_ALLOWED_HOSTS` - Allowed hostnames
- `QFIELDCLOUD_TLS_CERT/KEY` - SSL certificate paths

---

## 🔍 What You Can Explore

### **1. View QField Cloud Source Code:**

```bash
# Navigate to Django apps
cd /opt/qfieldcloud/docker-app/qfieldcloud

# List existing apps
ls -la
```

**Expected structure:**
```
qfieldcloud/
├── __init__.py
├── settings.py              # Django settings
├── urls.py                  # URL routing
├── wsgi.py
├── core/                    # Core app (Users, Projects)
│   ├── models.py           # Database models
│   ├── views/              # API views
│   ├── serializers.py      # API serializers
│   └── tests/              # Unit tests
├── authentication/          # Auth app
│   ├── models.py
│   ├── views.py
│   └── serializers.py
├── subscription/            # Subscription management
├── filestorage/             # MinIO integration
└── [YOUR_CUSTOM_APP]/      # Add custom apps here
```

---

### **2. Explore Key Files:**

```bash
# Main Django settings
cat docker-app/qfieldcloud/qfieldcloud/settings.py

# URL routing (API endpoints)
cat docker-app/qfieldcloud/qfieldcloud/urls.py

# User model
cat docker-app/qfieldcloud/core/models.py

# Project model
grep -A 50 "class Project" docker-app/qfieldcloud/core/models.py

# API views
ls -la docker-app/qfieldcloud/core/views/
```

---

### **3. Check Database Schema:**

```bash
# Show all migrations
docker compose exec app python manage.py showmigrations

# Show Django models
docker compose exec app python manage.py shell -c "from django.apps import apps; [print(m) for m in apps.get_models()]"
```

---

### **4. Explore API Endpoints:**

```bash
# Test API status (from VPS)
curl http://localhost:8000/api/v1/status/

# Or from outside
curl https://srv1083126.hstgr.cloud/api/v1/status/

# List all URL patterns
docker compose exec app python manage.py show_urls
```

---

### **5. Check Backups:**

```bash
# Local backups
ls -lh /opt/qfieldcloud/backups/

# View backup log
tail -50 /var/log/qfieldcloud_backup.log

# Backblaze B2 backups (offsite)
rclone ls backblaze:qfieldcloud-backups-velocityfibre

# Test backup manually
cd /opt/qfieldcloud && bash backup.sh
```

---

## 🛠️ What Can Be Modified

### **✅ Safe to Edit:**

#### **1. Create Custom Django Apps**
```bash
cd /opt/qfieldcloud
docker compose exec app python manage.py startapp my_custom_app
mv my_custom_app docker-app/qfieldcloud/

# Add to settings
nano docker-app/qfieldcloud/qfieldcloud/settings.py
# Add 'qfieldcloud.my_custom_app' to INSTALLED_APPS

# Create migrations
docker compose exec app python manage.py makemigrations my_custom_app
docker compose exec app python manage.py migrate

# Restart
docker compose restart app
```

#### **2. Modify Environment Variables**
```bash
nano /opt/qfieldcloud/.env
# Make changes
# Then restart: docker compose restart app
```

#### **3. Add Custom Nginx Configuration**
```bash
nano /opt/qfieldcloud/conf/nginx/config.d/custom.conf
# Add your config
docker compose restart nginx
```

#### **4. Modify Backup Schedule**
```bash
# Edit cron jobs
crontab -e

# View current cron
crontab -l
```

---

### **⚠️ Modify with Caution:**

#### **1. Docker Compose Files**
```bash
nano /opt/qfieldcloud/docker-compose.yml

# Always test configuration first
docker compose config

# Then apply
docker compose down
docker compose up -d
```

#### **2. Existing QField Cloud Code**
```bash
# Don't modify core files unless you know what you're doing
# Changes may be overwritten on updates
/opt/qfieldcloud/docker-app/qfieldcloud/core/
/opt/qfieldcloud/docker-app/qfieldcloud/authentication/
```

---

### **❌ Don't Touch:**

1. **Database files directly** - Always use Django migrations
2. **MinIO data directory** - Use MinIO commands/API
3. **SSL certificates** - Managed automatically by Let's Encrypt
4. **Docker volumes** - Managed by Docker Compose

---

## 📊 System Monitoring

### **Check Resource Usage:**

```bash
# Disk space
df -h

# Memory usage
free -h

# Docker container stats (live)
docker stats

# CPU info
nproc
lscpu | grep "Model name"

# Top processes
top
# Press 'q' to quit
```

---

### **Monitor Logs in Real-Time:**

```bash
# All services
docker compose logs -f

# Filter by service
docker compose logs -f app
docker compose logs -f nginx
docker compose logs -f db

# Show timestamps
docker compose logs -f --timestamps app

# Follow last 20 lines
docker compose logs -f --tail 20 app
```

---

### **Check Backup Status:**

```bash
# View backup log
tail -50 /var/log/qfieldcloud_backup.log

# Check cron job
crontab -l

# Last backup time
ls -lth /opt/qfieldcloud/backups/ | head -5

# Test backup manually
cd /opt/qfieldcloud && bash backup.sh
```

---

## 🔧 Development Workflow

### **1. Create a Test Django App:**

```bash
# SSH to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud

# Create new Django app
docker compose exec app python manage.py startapp fiber_tracker
mv fiber_tracker docker-app/qfieldcloud/

# Edit settings to add app
nano docker-app/qfieldcloud/qfieldcloud/settings.py
# Add 'qfieldcloud.fiber_tracker' to INSTALLED_APPS

# Create a simple model
cat > docker-app/qfieldcloud/fiber_tracker/models.py << 'EOF'
from django.db import models
from qfieldcloud.core.models import Project

class FiberInstallation(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    fiber_length_meters = models.DecimalField(max_digits=10, decimal_places=2)
    cable_type = models.CharField(max_length=50)
    installed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.project.name} - {self.fiber_length_meters}m"
EOF

# Create migrations
docker compose exec app python manage.py makemigrations fiber_tracker
docker compose exec app python manage.py migrate

# Restart app
docker compose restart app

# Verify in Django shell
docker compose exec app python manage.py shell
# >>> from qfieldcloud.fiber_tracker.models import FiberInstallation
# >>> FiberInstallation.objects.all()
```

---

### **2. Add Admin Interface:**

```bash
# Create admin.py
cat > docker-app/qfieldcloud/fiber_tracker/admin.py << 'EOF'
from django.contrib import admin
from .models import FiberInstallation

@admin.register(FiberInstallation)
class FiberInstallationAdmin(admin.ModelAdmin):
    list_display = ('project', 'fiber_length_meters', 'cable_type', 'installed_at')
    list_filter = ('cable_type', 'installed_at')
    search_fields = ('project__name',)
EOF

# Restart
docker compose restart app

# Access admin panel
# https://srv1083126.hstgr.cloud/admin/
# Login with: Hein / velo2025
```

---

### **3. Create API Endpoint:**

```bash
# Create serializer
cat > docker-app/qfieldcloud/fiber_tracker/serializers.py << 'EOF'
from rest_framework import serializers
from .models import FiberInstallation

class FiberInstallationSerializer(serializers.ModelSerializer):
    class Meta:
        model = FiberInstallation
        fields = '__all__'
EOF

# Create view
cat > docker-app/qfieldcloud/fiber_tracker/views.py << 'EOF'
from rest_framework import viewsets
from .models import FiberInstallation
from .serializers import FiberInstallationSerializer

class FiberInstallationViewSet(viewsets.ModelViewSet):
    queryset = FiberInstallation.objects.all()
    serializer_class = FiberInstallationSerializer
EOF

# Create urls
cat > docker-app/qfieldcloud/fiber_tracker/urls.py << 'EOF'
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FiberInstallationViewSet

router = DefaultRouter()
router.register(r'installations', FiberInstallationViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
EOF

# Add to main urls.py
nano docker-app/qfieldcloud/qfieldcloud/urls.py
# Add: path('api/v1/fiber/', include('qfieldcloud.fiber_tracker.urls')),

# Restart
docker compose restart app

# Test API
curl https://srv1083126.hstgr.cloud/api/v1/fiber/installations/
```

---

### **4. Run Tests:**

```bash
# Run all tests
docker compose exec app python manage.py test

# Run tests for specific app
docker compose exec app python manage.py test fiber_tracker

# Run with verbosity
docker compose exec app python manage.py test --verbosity=2

# Check code style
docker compose exec app flake8 fiber_tracker
```

---

## 🌐 Web Access

### **QField Cloud Web Interface:**

| Service | URL |
|---------|-----|
| **Main UI** | https://srv1083126.hstgr.cloud |
| **Admin Panel** | https://srv1083126.hstgr.cloud/admin/ |
| **API Root** | https://srv1083126.hstgr.cloud/api/v1/ |
| **API Status** | https://srv1083126.hstgr.cloud/api/v1/status/ |
| **API Docs** | https://srv1083126.hstgr.cloud/swagger/ |

---

### **Your Credentials:**

```
Username: Hein
Password: velo2025
Email: hein@velocityfibre.co.za
Access Level: Full superuser/admin
```

---

### **Other User Accounts:**

| Username | Email | Password | Role |
|----------|-------|----------|------|
| admin | admin@velocityfibre.co.za | velo2025 | Superuser |
| Hein | hein@velocityfibre.co.za | velo2025 | Superuser |
| Jaun | jaun@velocityfibre.co.za | velo2025 | Superuser |
| Wian | wian@gameplanfibre.com | wianwian1 | Superuser |
| louisdup | louisrdup@gmail.com | velo2025 | Superuser |

---

## 🗄️ Database Access

### **PostgreSQL Connection Details:**

| Setting | Value |
|---------|-------|
| **Host** | srv1083126.hstgr.cloud |
| **Port** | 5433 (external) |
| **Database** | qfieldcloud_db |
| **User** | qfieldcloud_db_admin |
| **Password** | c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753 |

---

### **Connect from Local Machine:**

```bash
# Using psql
psql -h srv1083126.hstgr.cloud -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db

# Using connection string
postgresql://qfieldcloud_db_admin:c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753@srv1083126.hstgr.cloud:5433/qfieldcloud_db
```

**Or use a GUI tool:**
- **pgAdmin:** https://www.pgadmin.org/
- **DBeaver:** https://dbeaver.io/
- **DataGrip:** https://www.jetbrains.com/datagrip/

---

## 📦 MinIO Object Storage

### **MinIO Access:**

| Setting | Value |
|---------|-------|
| **API Endpoint** | http://srv1083126.hstgr.cloud:8009 |
| **Console** | http://srv1083126.hstgr.cloud:8010 |
| **Access Key** | minioadmin |
| **Secret Key** | minioadmin |
| **Bucket** | qfieldcloud-prod |

---

### **MinIO Commands:**

```bash
# List buckets
docker compose exec minio mc alias set local http://localhost:9000 minioadmin minioadmin
docker compose exec minio mc ls local/

# List files in bucket
docker compose exec minio mc ls local/qfieldcloud-prod/

# Check bucket size
docker compose exec minio mc du local/qfieldcloud-prod/
```

---

## 🔄 Backblaze B2 Backup

### **Backup Configuration:**

| Setting | Value |
|---------|-------|
| **Bucket Name** | qfieldcloud-backups-velocityfibre |
| **Bucket ID** | bfecce10591c25b396ab0017 |
| **Region** | EU Central (eu-central-003) |
| **Schedule** | Daily at 2:00 AM UTC |
| **Retention** | Unlimited (cloud), 7 days (local) |

---

### **Backup Commands:**

```bash
# List backups in Backblaze B2
rclone ls backblaze:qfieldcloud-backups-velocityfibre

# Download specific backup
rclone copy backblaze:qfieldcloud-backups-velocityfibre/qfieldcloud_db_20251029_063745.sql.gz /tmp/

# Run backup manually
cd /opt/qfieldcloud && bash backup.sh

# View backup log
tail -50 /var/log/qfieldcloud_backup.log

# Check cron schedule
crontab -l
```

---

## 🚨 Emergency & Troubleshooting

### **If Something Breaks:**

```bash
# 1. Check what's running
docker compose ps

# 2. View error logs
docker compose logs app --tail 100

# 3. Restart services
docker compose restart

# 4. If that doesn't work, full restart
docker compose down
docker compose up -d

# 5. Check specific service
docker compose logs nginx --tail 50
docker compose logs db --tail 50
```

---

### **Common Issues:**

#### **Issue: Container won't start**
```bash
# Check why it failed
docker compose logs <service_name>

# Check if port is already in use
sudo ss -tlnp | grep ':80\|:443\|:5432'

# Restart just that service
docker compose restart <service_name>
```

#### **Issue: Database connection errors**
```bash
# Check database is running
docker compose ps db

# Check database logs
docker compose logs db --tail 50

# Test connection
docker compose exec db pg_isready -U qfieldcloud_db_admin
```

#### **Issue: Static files not loading**
```bash
# Collect static files
docker compose exec app python manage.py collectstatic --noinput

# Restart nginx
docker compose restart nginx
```

#### **Issue: Out of disk space**
```bash
# Check disk usage
df -h

# Clean old Docker images
docker system prune -a

# Check backup size
du -sh /opt/qfieldcloud/backups/
```

---

### **Restore from Backup:**

#### **Restore Database:**
```bash
# 1. List available backups
ls -lh /opt/qfieldcloud/backups/
# Or from B2
rclone ls backblaze:qfieldcloud-backups-velocityfibre

# 2. Download from B2 (if needed)
rclone copy backblaze:qfieldcloud-backups-velocityfibre/qfieldcloud_db_YYYYMMDD_HHMMSS.sql.gz /tmp/

# 3. Stop application
docker compose stop app worker_wrapper

# 4. Restore database
gunzip /tmp/qfieldcloud_db_YYYYMMDD_HHMMSS.sql.gz
docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db < /tmp/qfieldcloud_db_YYYYMMDD_HHMMSS.sql

# 5. Restart application
docker compose start app worker_wrapper

# 6. Verify
docker compose ps
```

#### **Restore Configuration:**
```bash
# Download config backup
rclone copy backblaze:qfieldcloud-backups-velocityfibre/configs_YYYYMMDD_HHMMSS.tar.gz /tmp/

# Extract (will restore to /opt/qfieldcloud/)
tar xzf /tmp/configs_YYYYMMDD_HHMMSS.tar.gz -C /

# Restart services
docker compose down
docker compose up -d
```

---

## 💡 Tips for Using Claude Code

### **Useful Prompts for Claude:**

1. **Exploration:**
   - "Show me the structure of the QField Cloud core app"
   - "What API endpoints are available?"
   - "Explain how authentication works in this codebase"
   - "Show me recent database migrations"
   - "List all Django models"

2. **Development:**
   - "Help me create a Django app for fiber installation tracking"
   - "Add a custom API endpoint for quality validation"
   - "Create a model for inventory management"
   - "Write a Django signal to validate data on upload"

3. **Debugging:**
   - "Check the app logs for errors"
   - "Why isn't my custom field showing up?"
   - "Test the database connection"
   - "Find all references to the Project model"

4. **Understanding:**
   - "How does QField Cloud handle file uploads?"
   - "Explain the subscription system"
   - "Show me how projects are synchronized"

---

### **Claude Code Best Practices:**

1. **Set working directory first:**
   ```bash
   cd /opt/qfieldcloud
   ```

2. **Use Claude to explore before modifying:**
   - Read existing code
   - Understand patterns
   - Follow Django best practices

3. **Test changes in Django shell:**
   ```bash
   docker compose exec app python manage.py shell
   ```

4. **Always check logs after changes:**
   ```bash
   docker compose logs app --tail 20
   ```

---

## 📚 Documentation & Resources

### **Local Documentation:**
```
/home/louisdup/VF/vps/hostinger/qfield/docs/
├── ACCESS.md              - Full credentials & access info
├── BACKUP_SYSTEM.md       - Comprehensive backup documentation
├── DEPLOYMENT.md          - Deployment procedures
├── TROUBLESHOOTING.md     - Common issues & solutions
└── HEIN_ACCESS_GUIDE.md   - This document
```

### **Online Resources:**

| Resource | URL |
|----------|-----|
| **QField Cloud GitHub** | https://github.com/opengisch/qfieldcloud |
| **QField Documentation** | https://docs.qfield.org |
| **QField Cloud API Docs** | https://docs.qfield.org/reference/qfieldcloud/api/ |
| **Django Documentation** | https://docs.djangoproject.com/ |
| **Django REST Framework** | https://www.django-rest-framework.org/ |
| **PostGIS Documentation** | https://postgis.net/documentation/ |

---

## 📝 Quick Reference Commands

### **Copy-Paste Ready:**

**Check everything is running:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose ps"
```

**View recent logs:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose logs app --tail 50"
```

**Django shell (remote):**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose exec app python manage.py shell"
```

**Full health check:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 << 'EOFCHECK'
cd /opt/qfieldcloud
echo "=== Services Status ==="
docker compose ps
echo ""
echo "=== Disk Usage ==="
df -h | grep -E "Filesystem|/dev/sda1"
echo ""
echo "=== Memory Usage ==="
free -h
echo ""
echo "=== Database Connection ==="
docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT COUNT(*) as total_users FROM core_user; SELECT COUNT(*) as total_projects FROM core_project;"
echo ""
echo "=== Recent App Logs ==="
docker compose logs app --tail 10
EOFCHECK
```

---

## 🎯 Summary

**You have:**
- ✅ Full root access to the VPS
- ✅ Access to all source code
- ✅ Ability to create custom Django apps
- ✅ Full database access
- ✅ Superuser access to web interface
- ✅ Backup system access

**Remember:**
- ⚠️ Be careful editing production `.env` or core QField Cloud files
- ✅ Test changes in development first if possible
- ✅ Everything is backed up daily to Backblaze B2
- ✅ Claude Code can help you understand and modify the codebase
- ✅ Check documentation in `/home/louisdup/VF/vps/hostinger/qfield/docs/`

**For help:**
1. Check local documentation
2. Use Claude Code to explore codebase
3. Check QField Cloud GitHub issues
4. Ask Louis or the team

---

**Happy developing! 🚀**

---

**Document Version:** 1.0
**Last Updated:** 2025-10-29
**Maintained By:** Louis & Team
