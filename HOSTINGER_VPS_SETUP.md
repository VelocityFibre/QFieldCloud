# Hostinger VPS Setup Guide for QFieldCloud

**Date**: 2025-11-06
**Purpose**: Complete guide to deploy QFieldCloud on Hostinger VPS with proper storage configuration

---

## 🔍 Issue Analysis: Why Uploads Were Failing

### Root Cause
The upload failures were caused by **missing persistent storage configuration**. The system needs either:
- **S3-compatible storage** (like MinIO, AWS S3, DigitalOcean Spaces)
- **WebDAV storage** (like Nextcloud, ownCloud)

Without proper storage, uploaded files have nowhere to be saved permanently, causing project status to show as "failed" even though the upload HTTP request completed successfully.

### Solution
Use **MinIO** - an S3-compatible object storage server that runs in Docker alongside QFieldCloud. This is included in the standalone docker-compose configuration and is perfect for VPS deployments.

---

## 📋 Prerequisites

1. **Hostinger VPS** with:
   - Ubuntu 20.04+ or Debian 11+
   - At least 4GB RAM (8GB+ recommended)
   - At least 20GB free disk space (more if storing large projects)
   - Docker and Docker Compose installed

2. **Domain name** (optional but recommended):
   - Pointed to your VPS IP address
   - For SSL/HTTPS setup with Let's Encrypt

3. **Access**:
   - SSH access to VPS
   - Root or sudo privileges

---

## 🚀 Step-by-Step Deployment

### Step 1: Install Docker (if not already installed)

```bash
# Update package list
sudo apt update

# Install dependencies
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# Add Docker GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add your user to docker group (optional, to run docker without sudo)
sudo usermod -aG docker $USER

# Verify installation
docker --version
docker compose version
```

### Step 2: Clone and Configure QFieldCloud

```bash
# Clone the repository
cd /opt  # or your preferred directory
git clone https://github.com/VelocityFibre/QFieldCloud.git
cd QFieldCloud

# The .env file has been created with default values
# Edit it with your specific configuration
nano .env
```

### Step 3: Configure the .env File

Edit the `.env` file and update these CRITICAL values:

```bash
# 1. Generate secure random keys
# Run these commands to generate secure keys:
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(50))"
python3 -c "import secrets; print('SALT_KEY=' + secrets.token_urlsafe(32))"

# 2. Set secure passwords for databases
POSTGRES_PASSWORD=your_secure_postgres_password_here
GEODB_PASSWORD=your_secure_geodb_password_here
MINIO_ROOT_PASSWORD=your_secure_minio_password_here

# 3. Update MinIO credentials in STORAGE settings
STORAGE_ACCESS_KEY_ID=qfieldcloud_admin
STORAGE_SECRET_ACCESS_KEY=your_secure_minio_password_here

# 4. Update the STORAGES JSON with the same MinIO password
STORAGES={"default":{"BACKEND":"qfieldcloud.filestorage.backend.QfcS3Boto3Storage","OPTIONS":{"access_key":"qfieldcloud_admin","secret_key":"your_secure_minio_password_here","bucket_name":"qfieldcloud-dev","region_name":"us-east-1","endpoint_url":"http://minio:9000"},"QFC_IS_LEGACY":true}}

# 5. Set your domain or IP address
QFIELDCLOUD_HOST=your-vps-ip-or-domain.com
DJANGO_ALLOWED_HOSTS=localhost 127.0.0.1 your-vps-ip-or-domain.com

# 6. Set your email for Let's Encrypt (if using SSL)
LETSENCRYPT_EMAIL=your-email@example.com
```

### Step 4: Build and Start Services

```bash
# Build and start all containers
docker compose up -d --build

# This will start:
# - PostgreSQL database (db)
# - PostGIS geodb (geodb)
# - MinIO storage (minio)
# - Django app (app)
# - Worker wrapper (worker_wrapper)
# - Nginx reverse proxy (nginx)
# - Memcached (memcached)
# - Ofelia scheduler (ofelia)
# - QGIS worker (qgis)
```

### Step 5: Initialize the Database

```bash
# Run migrations to set up database schema
docker compose exec app python manage.py migrate

# Collect static files (CSS, JS, images)
docker compose exec app python manage.py collectstatic --noinput
```

### Step 6: Create Admin User

```bash
# Create superuser account
docker compose exec app python manage.py createsuperuser

# You'll be prompted for:
# - Username
# - Email address
# - Password (enter twice)
```

### Step 7: Verify Installation

```bash
# Check all containers are running
docker compose ps

# You should see all services as "Up" or "running"

# Check the health status endpoint
curl http://localhost/api/v1/status/

# Expected response should include:
# {
#   "database": "ok",
#   "storage": "ok",
#   ...
# }
```

### Step 8: Access QFieldCloud

1. **Web Interface**:
   - `http://your-vps-ip` or `http://your-domain.com`
   - Login with the superuser account you created

2. **Admin Interface**:
   - `http://your-vps-ip/admin/` or `http://your-domain.com/admin/`
   - Manage users, projects, and system settings

3. **MinIO Console** (Storage Management):
   - `http://your-vps-ip:9001` or `http://your-domain.com:9001`
   - Login with `MINIO_ROOT_USER` and `MINIO_ROOT_PASSWORD` from .env
   - You can browse uploaded files here

---

## 🔐 SSL/HTTPS Setup (Recommended for Production)

### Using Let's Encrypt (Free SSL)

1. **Ensure your domain points to your VPS**:
   ```bash
   # Test DNS resolution
   nslookup your-domain.com
   ```

2. **Update .env**:
   ```bash
   QFIELDCLOUD_HOST=your-domain.com
   LETSENCRYPT_EMAIL=your-email@example.com
   LETSENCRYPT_STAGING=0
   ```

3. **Initialize Let's Encrypt**:
   ```bash
   ./scripts/init_letsencrypt.sh
   ```

4. **Restart nginx**:
   ```bash
   docker compose restart nginx
   ```

Your site should now be accessible via `https://your-domain.com`

---

## 📊 Testing File Uploads

### Test 1: Small File Upload (via Web Interface)

1. Login to QFieldCloud web interface
2. Create a new project or open existing project
3. Upload a small test file (e.g., 1MB image)
4. Check project status - should show as "successful" not "failed"

### Test 2: Large File Upload (1GB+ photos)

1. Use QField mobile app or QGIS with QFieldSync plugin
2. Upload project with large photos (1GB+)
3. Monitor upload progress
4. Check server logs if needed:
   ```bash
   docker compose logs -f app worker_wrapper
   ```

### Test 3: Verify Files in MinIO

1. Access MinIO console: `http://your-vps-ip:9001`
2. Login with MinIO credentials
3. Browse `qfieldcloud-dev` bucket
4. You should see uploaded files organized by project

---

## 🛠️ Troubleshooting

### Issue: "Storage status not ok"

**Check MinIO is running**:
```bash
docker compose ps minio
docker compose logs minio
```

**Verify MinIO credentials match in .env**:
- `MINIO_ROOT_PASSWORD` must match `STORAGE_SECRET_ACCESS_KEY`
- Both must be in the `STORAGES` JSON configuration

**Test MinIO connectivity**:
```bash
# From inside app container
docker compose exec app curl http://minio:9000
```

### Issue: "Database connection failed"

**Check PostgreSQL is running**:
```bash
docker compose ps db
docker compose logs db
```

**Verify database credentials**:
```bash
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT 1;"
```

### Issue: "Upload completes but status shows failed"

**Check worker logs**:
```bash
docker compose logs -f worker_wrapper
```

**Verify storage backend**:
```bash
# Run Django shell
docker compose exec app python manage.py shell

# In shell:
from django.core.files.storage import default_storage
print(default_storage.check_status())  # Should return True
```

### Issue: "502 Bad Gateway"

**Check app container**:
```bash
docker compose logs app
docker compose restart app nginx
```

**Verify Gunicorn is running**:
```bash
docker compose exec app ps aux | grep gunicorn
```

---

## 📁 Directory Structure on VPS

```
/opt/QFieldCloud/
├── .env                          # Environment configuration (YOU CREATED THIS)
├── docker-compose.yml            # Main docker-compose file
├── docker-compose.override.standalone.yml  # Standalone overrides (includes MinIO, DB)
├── docker-app/                   # Django application code
├── docker-nginx/                 # Nginx configuration
├── docker-qgis/                  # QGIS worker image
├── conf/                         # Configuration files
│   ├── nginx/                    # Nginx configs and SSL certs
│   └── certbot/                  # Let's Encrypt certificates
└── scripts/                      # Helper scripts
```

### Docker Volumes (Persistent Data)

```bash
# List all volumes
docker volume ls | grep qfieldcloud

# Important volumes:
# - qfieldcloud_postgres_data      (PostgreSQL database)
# - qfieldcloud_geodb_data         (GeoDB database)
# - qfieldcloud_minio_data1-4      (MinIO file storage)
# - qfieldcloud_static_volume      (Static files - CSS, JS)
# - qfieldcloud_media_volume       (Media files)
```

**⚠️ IMPORTANT**: These volumes contain all your data. Back them up regularly!

---

## 💾 Backup Strategy

### Backup Databases

```bash
# Backup main database
docker compose exec -T db pg_dump -U qfieldcloud_db_admin qfieldcloud_db > backup_db_$(date +%Y%m%d).sql

# Backup geodb
docker compose exec -T geodb pg_dump -U qfieldcloud_geodb_admin qfieldcloud_geodb > backup_geodb_$(date +%Y%m%d).sql
```

### Backup MinIO Storage

```bash
# Install MinIO client
wget https://dl.min.io/client/mc/release/linux-amd64/mc
chmod +x mc
sudo mv mc /usr/local/bin/

# Configure MinIO client
mc alias set qfc http://localhost:9000 qfieldcloud_admin YOUR_MINIO_PASSWORD

# Backup all data
mc mirror qfc/qfieldcloud-dev /backup/minio/qfieldcloud-dev/
```

### Automated Backup Script

Create `/opt/backup_qfieldcloud.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backup/qfieldcloud"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup databases
docker compose -f /opt/QFieldCloud/docker-compose.yml exec -T db pg_dump -U qfieldcloud_db_admin qfieldcloud_db | gzip > $BACKUP_DIR/db_$DATE.sql.gz

docker compose -f /opt/QFieldCloud/docker-compose.yml exec -T geodb pg_dump -U qfieldcloud_geodb_admin qfieldcloud_geodb | gzip > $BACKUP_DIR/geodb_$DATE.sql.gz

# Backup MinIO (if mc is configured)
mc mirror qfc/qfieldcloud-dev $BACKUP_DIR/minio_$DATE/

# Keep only last 7 days of backups
find $BACKUP_DIR -type f -mtime +7 -delete

echo "Backup completed: $DATE"
```

Add to crontab for daily backups:
```bash
# Run daily at 2 AM
0 2 * * * /opt/backup_qfieldcloud.sh >> /var/log/qfieldcloud_backup.log 2>&1
```

---

## 🔍 Monitoring and Logs

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f app
docker compose logs -f worker_wrapper
docker compose logs -f nginx
docker compose logs -f minio

# Last 100 lines
docker compose logs --tail=100 app
```

### Monitor Resource Usage

```bash
# Container stats (CPU, memory, etc.)
docker stats

# Disk usage
docker system df
df -h

# Database size
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT pg_size_pretty(pg_database_size('qfieldcloud_db'));"
```

---

## 🔧 Maintenance

### Update QFieldCloud

```bash
cd /opt/QFieldCloud

# Pull latest code
git pull

# Rebuild and restart services
docker compose down
docker compose up -d --build

# Run any new migrations
docker compose exec app python manage.py migrate
docker compose exec app python manage.py collectstatic --noinput
```

### Restart Services

```bash
# Restart all
docker compose restart

# Restart specific service
docker compose restart app
docker compose restart worker_wrapper
```

### Clean Up Docker

```bash
# Remove unused images
docker image prune -a

# Remove unused volumes (CAREFUL!)
docker volume prune

# Full cleanup (CAREFUL!)
docker system prune -a --volumes
```

---

## 📞 Support and Resources

### Documentation
- **QFieldCloud Docs**: https://docs.qfield.org
- **Docker Docs**: https://docs.docker.com
- **MinIO Docs**: https://min.io/docs

### Getting Help
- **QFieldCloud Issues**: https://github.com/opengisch/qfieldcloud/issues
- **QField Community**: https://qfield.org/community

### Important Files to Keep Secure
- `.env` - Contains all passwords and secrets
- `conf/nginx/certs/` - SSL certificates
- Database backups

---

## ✅ Post-Deployment Checklist

- [ ] All Docker containers are running (`docker compose ps`)
- [ ] Database is accessible and migrations completed
- [ ] MinIO storage is accessible at `:9001`
- [ ] Health check returns "ok" for database and storage
- [ ] Admin user created and can login
- [ ] Test file upload succeeds (status not "failed")
- [ ] SSL/HTTPS configured (if using domain)
- [ ] Backups configured and tested
- [ ] Firewall configured (ports 80, 443 open)
- [ ] Monitoring set up
- [ ] `.env` file backed up securely (off-server)

---

## 🎉 Success!

Your QFieldCloud instance is now running on Hostinger VPS with:
- ✅ PostgreSQL database for project data
- ✅ MinIO S3-compatible storage for files
- ✅ Proper storage backend configuration
- ✅ File uploads working correctly
- ✅ SSL/HTTPS (if configured)
- ✅ Admin access

**Access your QFieldCloud**:
- Web: `https://your-domain.com`
- Admin: `https://your-domain.com/admin/`
- MinIO Console: `https://your-domain.com:9001`

---

**Questions or Issues?**
Check the Troubleshooting section above or review the logs with `docker compose logs`
