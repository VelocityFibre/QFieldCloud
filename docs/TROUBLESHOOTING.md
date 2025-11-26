# QFieldCloud Troubleshooting Guide

## Issue: Admin UI Not Loading Styles (500 Error - Missing Static Files)

**Problem:** When accessing `/admin/`, the page loads but without CSS/JavaScript, showing "Sad Nyuki 500 Internal Server Error"

**Root Cause:** Static files not being served by nginx in production mode with `DEBUG=0`

### Solution:

#### Option 1: Enable DEBUG Mode (Current Setup)
Set `DEBUG=1` in `.env` file:
```bash
DEBUG=1
```

This allows Django to serve static files directly, which works but is not recommended for high-traffic production.

#### Option 2: Proper Static Files Setup (Recommended for Production)

1. **Create shared volume for static files** - Already done in `docker-compose.override.prod.yml`:
```yaml
services:
  app:
    volumes:
      - staticfiles:/usr/src/app/staticfiles

  nginx:
    volumes:
      - staticfiles:/usr/src/app/staticfiles:ro
```

2. **Configure nginx to serve static files** - Already done in `conf/nginx/config.d/staticfiles.conf`:
```nginx
location /staticfiles/ {
    alias /usr/src/app/staticfiles/;
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

3. **Collect static files after deployment**:
```bash
docker compose exec app python manage.py collectstatic --noinput
```

4. **Restart nginx**:
```bash
docker compose restart nginx
```

#### Verification:
Test if static files are accessible:
```bash
curl -I https://srv1083126.hstgr.cloud/staticfiles/favicon.ico
# Should return: HTTP/1.1 200 OK
```

### Error Details:
The error was: `ValueError: Missing staticfiles manifest entry for 'vendor/bootswatch/default/bootstrap.min.css'`

This occurs because with `DEBUG=0`, Django uses `ManifestStaticFilesStorage` which requires:
1. All static files to be collected
2. A manifest file mapping original to hashed filenames
3. nginx to serve the static files (not Django)

---

## Issue: SSL Certificate Warnings

**Problem:** Browser shows "Your connection is not private" or "NET::ERR_CERT_AUTHORITY_INVALID"

**Root Cause:** Using self-signed certificates

### Solution:

**For Development/Testing (Current):**
- Click "Advanced" → "Proceed to srv1083126.hstgr.cloud" in browser
- In QField/QGIS, accept the certificate warning

**For Production (Optional - Get Let's Encrypt Certificate):**
```bash
cd /opt/qfieldcloud
bash scripts/init_letsencrypt.sh
```

Update `.env`:
```bash
QFIELDCLOUD_TLS_CERT="/etc/letsencrypt/live/${QFIELDCLOUD_HOST}/fullchain.pem"
QFIELDCLOUD_TLS_KEY="/etc/letsencrypt/live/${QFIELDCLOUD_HOST}/privkey.pem"
LETSENCRYPT_STAGING=0
```

Restart services:
```bash
docker compose down
docker compose up -d
```

---

## Issue: Can't Connect to VPS via SSH

**Problem:** `Permission denied (publickey)` or connection refused

### Solutions:

1. **Use correct SSH key**:
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

2. **If key is lost**, regenerate and add via Hostinger panel:
```bash
ssh-keygen -t ed25519 -f ~/.ssh/qfield_vps_new
```
Then add the public key through Hostinger VPS control panel.

3. **If SSH port changed**, specify port:
```bash
ssh -i ~/.ssh/qfield_vps -p 2222 root@72.61.166.168
```

---

## Issue: Services Not Starting

**Problem:** `docker compose ps` shows containers as "Exited" or "Restarting"

### Diagnosis:
```bash
cd /opt/qfieldcloud
docker compose ps
docker compose logs app --tail 50
docker compose logs db --tail 50
```

### Common Causes:

**1. Database not ready:**
- App waits for database connection
- Check: `docker compose logs db`
- Solution: Wait 30 seconds and restart app

**2. Port already in use:**
```bash
# Check what's using port 80/443
ss -tlnp | grep ':80\|:443'
```

**3. Out of disk space:**
```bash
df -h
# If low, clean up Docker:
docker system prune -a
```

**4. Environment variables missing:**
```bash
docker compose config
# Check for warnings about unset variables
```

---

## Issue: Static Files Not Updating

**Problem:** Made changes but they don't appear on the website

### Solution:
```bash
cd /opt/qfieldcloud

# Clear old static files
docker compose exec app rm -rf /usr/src/app/staticfiles/*

# Collect new static files
docker compose exec app python manage.py collectstatic --noinput --clear

# Restart app and nginx
docker compose restart app nginx

# Clear browser cache or use Ctrl+Shift+R
```

---

## Issue: Can't Login - Account Locked

**Problem:** "Account locked: too many login attempts"

### Solution:
```bash
docker compose exec app python manage.py shell << 'PYEOF'
from axes.models import AccessAttempt
AccessAttempt.objects.filter(username='USERNAME').delete()
print('Account unlocked')
PYEOF
```

Replace `USERNAME` with the actual username.

**Increase failure limit** (in `.env`):
```bash
# Settings already applied:
AXES_FAILURE_LIMIT=10
```

---

## Issue: Database Connection Errors

**Problem:** App can't connect to database

### Check database status:
```bash
docker compose ps db
docker compose logs db --tail 50
```

### Solution:
```bash
# Restart database
docker compose restart db

# Wait for it to be ready
docker compose exec db pg_isready -U qfieldcloud_db_admin

# Restart app
docker compose restart app
```

---

## Issue: Out of Memory

**Problem:** Services crashing, OOM (Out of Memory) errors

### Check memory usage:
```bash
free -h
docker stats --no-stream
```

### Solution:
```bash
# Reduce worker counts in .env:
GUNICORN_WORKERS=2
GUNICORN_THREADS=2
QFIELDCLOUD_WORKER_REPLICAS=1

# Restart services
docker compose down
docker compose up -d
```

---

## Issue: MinIO Storage Not Working

**Problem:** Can't upload files, storage errors

### Check MinIO:
```bash
docker compose logs minio --tail 50
docker compose exec minio mc admin info local
```

### Solution:
```bash
# Restart MinIO
docker compose restart minio

# Recreate buckets
docker compose up -d createbuckets
```

---

## Useful Monitoring Commands

### Check all service status:
```bash
docker compose ps
```

### View resource usage:
```bash
docker stats
```

### Check disk space:
```bash
df -h
du -sh /opt/qfieldcloud/*
```

### View all logs:
```bash
docker compose logs -f
```

### Restart everything:
```bash
docker compose down
docker compose up -d
```

### Nuclear option (full reset):
```bash
# WARNING: This deletes all data!
docker compose down -v
docker compose up -d --build
# Then re-run migrations and create users
```

---

## Getting Help

1. **Check logs first:**
   ```bash
   docker compose logs app --tail 100
   ```

2. **Check QFieldCloud documentation:**
   - https://docs.qfield.org
   - https://github.com/opengisch/qfieldcloud

3. **Check API status:**
   ```bash
   curl -k https://srv1083126.hstgr.cloud/api/v1/status/
   ```

4. **Test database connection:**
   ```bash
   docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT 1;"
   ```
