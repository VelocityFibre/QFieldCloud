# Quick Reference Commands

## Essential Access

### SSH to VPS
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

### Navigate to QFieldCloud
```bash
cd /opt/qfieldcloud
```

## Service Management

### Check Status
```bash
docker compose ps
```

### Start All Services
```bash
docker compose up -d
```

### Stop All Services
```bash
docker compose down
```

### Restart Specific Service
```bash
docker compose restart app
docker compose restart nginx
docker compose restart minio
```

### View Logs
```bash
# Follow logs
docker compose logs -f app

# Last 50 lines
docker compose logs app | tail -50

# Search for errors
docker compose logs app | grep -i error
```

### Resource Usage
```bash
docker stats
```

## Database Quick Commands

### Django Shell
```bash
docker compose exec app python manage.py shell
```

### Database Shell (Main DB)
```bash
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db
```

### Run Migrations
```bash
docker compose exec app python manage.py migrate
```

### Collect Static Files
```bash
docker compose exec app python manage.py collectstatic --noinput
```

## User Management

### Create Superuser
```bash
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person
user = Person.objects.create(username='username', email='user@example.com')
user.set_password('password')
user.is_staff = True
user.is_superuser = True
user.save()
PYEOF
```

### Reset Password
```bash
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person
user = Person.objects.get(username='username')
user.set_password('new_password')
user.save()
PYEOF
```

### List Users
```bash
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person
for user in Person.objects.all():
    print(f"{user.username} - {user.email}")
PYEOF
```

## Backup & Restore

### Manual Backup
```bash
/opt/qfieldcloud/backup.sh
```

### Check Backup Status
```bash
tail -50 /var/log/qfieldcloud_backup.log
```

### List Offsite Backups
```bash
rclone ls backblaze:qfieldcloud-backups-velocityfibre
```

### Restore Database
```bash
# Stop app first
docker compose stop app worker_wrapper

# Restore
gunzip < backups/backup.sql.gz | docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db

# Restart
docker compose start app worker_wrapper
```

## Health Checks

### API Status
```bash
curl https://qfield.fibreflow.app/api/v1/status/
```

### Admin Panel
```bash
curl -I https://qfield.fibreflow.app/admin/
```

### Static Files
```bash
curl -I https://qfield.fibreflow.app/staticfiles/favicon.ico
```

### MinIO Health
```bash
curl -I http://172.17.0.1:8009/minio/health/live
```

### Test Login
```bash
curl -X POST https://qfield.fibreflow.app/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"velo2025"}'
```

## Monitoring

### Watch Logs
```bash
docker compose logs -f app
```

### Disk Space
```bash
df -h
```

### Docker Volume Usage
```bash
docker system df -v
```

### Container Resource Usage
```bash
docker stats --no-stream
```

### Network Connections
```bash
netstat -tlnp | grep -E ":(80|443|8000)"
```

## Troubleshooting

### Restart Everything
```bash
docker compose down && docker compose up -d
```

### Check Container Logs
```bash
docker compose logs app | grep -i error
docker compose logs nginx | tail -20
docker compose logs minio | tail -20
```

### Verify Database Connection
```bash
docker compose exec app python manage.py check
```

### Test MinIO from App
```bash
docker compose exec app curl http://172.17.0.1:8009/minio/health/live
```

### Rebuild Containers
```bash
docker compose up -d --build --force-recreate
```

### Clean Docker System
```bash
# Remove stopped containers
docker container prune -f

# Remove unused images
docker image prune -a -f

# Remove unused volumes (CAREFUL!)
docker volume prune -f
```

## Configuration

### View Environment Variables
```bash
cat .env
```

### Edit Environment
```bash
nano .env
```

### Backup Configuration
```bash
cp .env .env.backup-$(date +%Y%m%d-%H%M%S)
```

### Reload After Config Change
```bash
docker compose down
docker compose up -d
```

### Validate Docker Compose
```bash
docker compose config
```

## SSL Certificates

### Check Expiry
```bash
openssl s_client -connect qfield.fibreflow.app:443 -servername qfield.fibreflow.app < /dev/null | openssl x509 -noout -dates
```

### Renew Certificate
```bash
docker compose run --rm certbot renew
docker compose restart nginx
```

### Check Certificate Details
```bash
openssl s_client -connect qfield.fibreflow.app:443 -servername qfield.fibreflow.app < /dev/null | openssl x509 -noout -text
```

## Performance

### Top Processes
```bash
top -b -n 1 | head -20
```

### Memory Usage
```bash
free -h
```

### Database Size
```bash
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT pg_size_pretty(pg_database_size('qfieldcloud_db'));"
```

### Large Tables
```bash
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size FROM pg_tables WHERE schemaname = 'public' ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC LIMIT 10;"
```

## Quick URLs

- **Web**: https://qfield.fibreflow.app
- **Admin**: https://qfield.fibreflow.app/admin/
- **API**: https://qfield.fibreflow.app/api/v1/
- **MinIO Console**: http://srv1083126.hstgr.cloud:8010
- **Status**: https://qfield.fibreflow.app/api/v1/status/

## Quick Credentials

### QFieldCloud
- **Users**: admin, Hein, Jaun, Wian, louisdup
- **Password**: velo2025

### MinIO Console
- **Username**: minioadmin
- **Password**: minioadmin

### SSH
- **Key**: ~/.ssh/qfield_vps
- **Host**: 72.61.166.168 or srv1083126.hstgr.cloud
- **User**: root

## Emergency Contacts

- **Team**: Velocity Fibre
- **Maintained by**: Louis du Plessis
- **Documentation**: /home/louisdup/VF/vps/hostinger/qfield/docs/

## Common Issues Quick Fix

### Static Files Not Loading
```bash
docker compose exec app python manage.py collectstatic --noinput
docker compose restart nginx
```

### File Uploads Failing
```bash
docker compose restart minio
docker compose logs app | grep -i error
```

### Database Connection Lost
```bash
docker compose restart db
docker compose restart app
```

### Services Not Starting
```bash
docker compose down
docker compose up -d --force-recreate
```

### Out of Disk Space
```bash
# Check space
df -h

# Clean docker
docker system prune -a -f

# Remove old backups
find /opt/qfieldcloud/backups -mtime +7 -delete
```
