# QField Agent - Operations Guide

**Quick reference for common operations and troubleshooting**

---

## Quick Links

- **Error History:** [docs/ERROR_LOG.md](../../ERROR_LOG.md) - All resolved errors with fixes
- **Database Queries:** [USEFUL_DB_QUERIES.sql](../../USEFUL_DB_QUERIES.sql)
- **Access Info:** [docs/ACCESS.md](../../docs/ACCESS.md)

---

## Service Status Commands

### Check All Services
```bash
# Docker containers
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /opt/qfieldcloud && docker compose ps"

# PM2 processes
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 status"

# API health
curl https://qfield.fibreflow.app/api/v1/status/
```

### Check Specific Services
```bash
# OES + Poles + Marketing Sync (PORT 8080 - changed Dec 1, 2025)
curl http://72.61.166.168:8080/api/health

# Database
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "docker exec qfieldcloud-db-1 pg_isready"

# nginx
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "docker exec qfieldcloud-nginx-1 nginx -t"
```

---

## User Management

### Query User
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /opt/qfieldcloud && docker compose exec -T app python manage.py shell << 'EOF'
from qfieldcloud.core.models import Person
user = Person.objects.filter(username='USERNAME').first()
if user:
    print(f'User: {user.username}')
    print(f'Email: {user.email}')
    print(f'Active: {user.is_active}')
    print(f'Superuser: {user.is_superuser}')
else:
    print('User not found')
EOF
"
```

### List All Users
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /opt/qfieldcloud && docker compose exec -T app python manage.py shell << 'EOF'
from qfieldcloud.core.models import Person
users = Person.objects.filter(is_active=True).values('username', 'email')
for u in users:
    print(f\"{u['username']}: {u['email']}\")
EOF
"
```

### Reset Password
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /opt/qfieldcloud && docker compose exec -T app python manage.py shell << 'EOF'
from qfieldcloud.core.models import Person
user = Person.objects.get(username='USERNAME')
user.set_password('NEW_PASSWORD')
user.save()
print('Password changed')
EOF
"
```

---

## Project Management

### List Projects
```bash
# Via API (PORT 8080 - changed Dec 1, 2025)
curl -s http://72.61.166.168:8080/api/projects | jq '.[] | {id, name}'

# Via Database
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db \
  -c \"SELECT id, name, owner_id FROM core_project ORDER BY name;\""
```

### Check Project Status
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db \
  -c \"SELECT id, name, created_at, updated_at FROM core_project WHERE id='PROJECT_ID';\""
```

---

## Service Operations

### Restart Services

**OES + Poles + Marketing Sync (PORT 8080):**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync"
# Service runs on port 8080 (changed from 3000 on Dec 1, 2025)
```

**QFieldCloud (all containers):**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /opt/qfieldcloud && docker compose restart"
```

**Specific container:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /opt/qfieldcloud && docker compose restart app"
```

### View Logs

**PM2 Logs:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 logs qfield-sync --lines 50"
```

**Docker Logs:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /opt/qfieldcloud && docker compose logs -f app"
```

---

## Troubleshooting Workflows

### User Can't Login

1. **Verify user exists:**
   ```bash
   # Query database for user
   ```

2. **Check credentials:**
   - Username (case-sensitive)
   - Password (from docs/ACCESS.md)
   - Server URL: https://qfield.fibreflow.app

3. **Test authentication:**
   ```bash
   curl -X POST https://qfield.fibreflow.app/api/v1/auth/login/ \
     -H "Content-Type: application/json" \
     -d '{"username":"USERNAME","password":"PASSWORD"}'
   ```

4. **Verify service:**
   ```bash
   curl https://qfield.fibreflow.app/api/v1/status/
   ```

5. **Mobile-specific:**
   - Exact server URL (no trailing slash)
   - Case-sensitive username
   - QField app up to date
   - Try delete/re-add server

### Service Not Responding

1. **Check if running:**
   ```bash
   pm2 status qfield-sync
   ```

2. **Check logs for errors:**
   ```bash
   pm2 logs qfield-sync --lines 100 --nostream
   ```

3. **Restart service:**
   ```bash
   pm2 restart qfield-sync
   ```

4. **Verify health:**
   ```bash
   curl http://localhost:8080/api/health
   ```

### Sync Failure

1. **Check process status:**
   ```bash
   pm2 status qfield-sync
   ```

2. **Review logs:**
   ```bash
   pm2 logs qfield-sync | tail -100
   ```

3. **Check for specific errors:**
   - Database connection
   - API token validity
   - File permissions
   - Disk space

4. **Restart if hung:**
   ```bash
   pm2 restart qfield-sync
   ```

### Layer Not Visible in QField

1. **Check file uploaded:**
   ```sql
   SELECT name, file_type FROM filestorage_file
   WHERE project_id='PROJECT_ID'
   ORDER BY created_at DESC LIMIT 10;
   ```

2. **Check project_details:**
   ```sql
   SELECT project_details FROM core_project
   WHERE id='PROJECT_ID';
   ```

3. **Verify layer valid:**
   ```sql
   SELECT
     jsonb_object_keys(project_details->'layers_by_id') as layer_id,
     project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as is_valid,
     project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'error_code' as error
   FROM core_project
   WHERE id='PROJECT_ID';
   ```

4. **Check processing jobs:**
   ```sql
   SELECT type, status, created_at FROM core_job
   WHERE project_id='PROJECT_ID'
   ORDER BY created_at DESC LIMIT 5;
   ```

---

## Emergency Recovery

### Firewall Lockout

**Symptoms:** SSH timeout, ping fails, VPS shows "Running"

**Recovery:**
1. Open Hostinger control panel: https://hpanel.hostinger.com
2. Find VPS: srv1083126.hstgr.cloud
3. Click "Manage" → "Console" or "Web Terminal"
4. Run: `sudo ufw disable`
5. Test: `ssh -i ~/.ssh/qfield_vps root@72.61.166.168`

**Full guide:** docs/deployment/EMERGENCY_RECOVERY.md

### All Services Down After Reboot

1. **Start Docker services:**
   ```bash
   cd /opt/qfieldcloud && docker compose up -d
   ```

2. **Wait for containers to be healthy:**
   ```bash
   docker compose ps
   ```

3. **Resurrect PM2 processes:**
   ```bash
   pm2 resurrect
   ```

4. **Or start manually:**
   ```bash
   cd /root/qfield-sync-ui
   pm2 start server.js --name qfield-sync
   pm2 save
   ```

5. **Verify all services:**
   ```bash
   curl https://qfield.fibreflow.app/api/v1/status/
   curl http://localhost:8080/api/health  # PORT 8080 (changed Dec 1, 2025)
   ```

### Database Connection Failed

1. **Check container running:**
   ```bash
   docker compose ps db
   ```

2. **Check logs:**
   ```bash
   docker compose logs db --tail=100
   ```

3. **Test connection:**
   ```bash
   docker exec qfieldcloud-db-1 pg_isready
   ```

4. **Restart if needed:**
   ```bash
   docker compose restart db
   ```

5. **Restart app after DB:**
   ```bash
   docker compose restart app worker_wrapper
   ```

---

## Deployment Procedures

### Deploy Theme Update

1. **Backup current files:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "cd /root/qfield-sync-ui/public && \
      cp index.html index.html.backup-$(date +%Y%m%d) && \
      cp poles.html poles.html.backup-$(date +%Y%m%d)"
   ```

2. **Upload new files:**
   ```bash
   scp -i ~/.ssh/qfield_vps \
     public/index.html public/poles.html public/marketing.html \
     root@72.61.166.168:/root/qfield-sync-ui/public/
   ```

3. **Verify (no restart needed for static files):**
   ```bash
   curl http://72.61.166.168:8080/ | grep "<title>"  # PORT 8080 (Dec 1, 2025)
   curl http://72.61.166.168:8080/poles | grep "<title>"
   curl http://72.61.166.168:8080/marketing | grep "<title>"  # NEW MODULE
   ```

4. **Commit to git:**
   ```bash
   git add public/*.html
   git commit -m "Update theme: [description]"
   git push
   ```

### Deploy Python Script Update

1. **Backup scripts:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "cd /root/oes_sync/scripts && \
      cp SCRIPT_NAME.py SCRIPT_NAME.py.backup-$(date +%Y%m%d)"
   ```

2. **Upload updated script:**
   ```bash
   scp -i ~/.ssh/qfield_vps \
     scripts/SCRIPT_NAME.py \
     root@72.61.166.168:/root/oes_sync/scripts/
   ```

3. **Make executable:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "chmod +x /root/oes_sync/scripts/SCRIPT_NAME.py"
   ```

4. **Restart service:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "pm2 restart qfield-sync"
   ```

5. **Verify:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "pm2 logs qfield-sync --lines 20"
   ```

### Update Configuration

1. **Backup .env:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "cp /root/qfield-sync-ui/.env /root/qfield-sync-ui/.env.backup-$(date +%Y%m%d)"
   ```

2. **Edit configuration:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "nano /root/qfield-sync-ui/.env"
   ```

3. **Restart service:**
   ```bash
   pm2 restart qfield-sync
   ```

4. **Verify:**
   ```bash
   pm2 logs qfield-sync --lines 20
   curl http://localhost:8080/api/health  # PORT 8080 (changed Dec 1, 2025)
   ```

---

## Monitoring

### Check Resource Usage
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker stats --no-stream"
```

### Check Disk Space
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "df -h"
```

### Check SSL Certificate
```bash
echo | openssl s_client -connect qfield.fibreflow.app:443 -servername qfield.fibreflow.app 2>/dev/null | openssl x509 -noout -dates
```

### Check Backup Status
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "rclone ls backblaze:qfieldcloud-backups-velocityfibre | tail -5"
```

---

## Common File Locations

### On VPS

**QFieldCloud:**
- Installation: `/opt/qfieldcloud/`
- Configuration: `/opt/qfieldcloud/.env`
- Docker compose: `/opt/qfieldcloud/docker-compose.yml`
- Backups: `/opt/qfieldcloud/backups/`

**OES Sync:**
- Server: `/root/qfield-sync-ui/`
- Scripts: `/root/oes_sync/scripts/`
- Data: `/root/oes_sync/data/`
- Config: `/root/qfield-sync-ui/.env`

**Poles Sync:**
- Scripts: `/root/poles_sync/scripts/`
- Data: `/root/poles_sync/data/`

### Local Repository

**Documentation:**
- docs/oes-sync/
- docs/poles-sync/
- docs/database/
- docs/deployment/

**Code:**
- scripts/ (OES Python)
- poles-sync-ui/scripts/ (Poles Python)
- integrated-server.js (Express server)
- public/ (HTML UIs)

---

## Safety Checklist

**Before ANY change:**
- [ ] Backup existing files
- [ ] Verify you're in correct directory
- [ ] Test in development if possible
- [ ] Have rollback plan

**After ANY change:**
- [ ] Verify service still running
- [ ] Check logs for errors
- [ ] Test functionality
- [ ] Document change

**Never:**
- ❌ Delete without backup
- ❌ Edit production DB schema
- ❌ Restart during active syncs
- ❌ Skip verification steps
- ❌ Force push to main branch

---

**This guide is used by the QField Agent to provide accurate, safe operational guidance.**
