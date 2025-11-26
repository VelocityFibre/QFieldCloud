# Deployment Procedures

## Pre-Deployment Checklist

- [ ] Backup current .env file
- [ ] Review changes to be deployed
- [ ] Check current service status
- [ ] Verify no users are actively uploading
- [ ] Ensure sufficient disk space
- [ ] Review docker-compose files

## Standard Deployment Workflow

### 1. Connect to VPS
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
```

### 2. Backup Current Configuration
```bash
# Backup .env
cp .env .env.backup-$(date +%Y%m%d-%H%M%S)

# Backup database (optional but recommended)
docker compose exec db pg_dump -U qfieldcloud_db_admin qfieldcloud_db | gzip > backups/pre-deploy-$(date +%Y%m%d-%H%M%S).sql.gz
```

### 3. Update Configuration Files
```bash
# Edit .env file
nano .env

# Or upload new .env from local
# (from local machine, not on VPS)
scp -i ~/.ssh/qfield_vps /home/louisdup/VF/vps/hostinger/qfield/config/.env.production.new root@72.61.166.168:/opt/qfieldcloud/.env
```

### 4. Verify Docker Compose Files
```bash
# Check current COMPOSE_FILE setting
grep COMPOSE_FILE .env

# List compose files
ls -la docker-compose*.yml

# Validate compose configuration
docker compose config
```

### 5. Stop Services
```bash
# Graceful shutdown
docker compose down

# Or stop specific services
docker compose stop app worker_wrapper
```

### 6. Pull Latest Images (if needed)
```bash
docker compose pull
```

### 7. Start Services
```bash
# Start all services
docker compose up -d --build

# Or rebuild specific services
docker compose up -d --build app nginx
```

### 8. Wait for Initialization
```bash
echo "Waiting 15 seconds for services to initialize..."
sleep 15
```

### 9. Verify Service Status
```bash
# Check all containers
docker compose ps

# Should see: app, db, geodb, nginx, minio, worker_wrapper, memcached, etc.
```

### 10. Run Migrations (if needed)
```bash
docker compose exec app python manage.py migrate
```

### 11. Collect Static Files (if static files changed)
```bash
docker compose exec app python manage.py collectstatic --noinput
```

### 12. Restart nginx (if static files updated)
```bash
docker compose restart nginx
```

### 13. Health Checks
```bash
# Check app logs
docker compose logs app | tail -50

# Check for errors
docker compose logs app | grep -i error | tail -20

# Test API endpoint
curl https://qfield.fibreflow.app/api/v1/status/

# Expected response:
# {"database":"ok","storage":"ok",...}
```

### 14. Test Critical Functions
```bash
# Test admin login
curl -X POST https://qfield.fibreflow.app/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"velo2025"}'

# Test MinIO connectivity (from app container)
docker compose exec app curl http://172.17.0.1:8009/minio/health/live
```

## Rollback Procedure

If deployment fails:

### 1. Stop New Deployment
```bash
docker compose down
```

### 2. Restore Previous Configuration
```bash
# Find backup
ls -lt .env.backup-*

# Restore
cp .env.backup-YYYYMMDD-HHMMSS .env
```

### 3. Restart Services
```bash
docker compose up -d
```

### 4. Verify Rollback
```bash
docker compose ps
curl https://qfield.fibreflow.app/api/v1/status/
```

## Common Deployment Scenarios

### Update Environment Variables Only
```bash
# 1. Backup .env
cp .env .env.backup-$(date +%Y%m%d-%H%M%S)

# 2. Edit .env
nano .env

# 3. Restart services
docker compose restart

# 4. Verify
docker compose logs app | tail -20
```

### Update Docker Images
```bash
# 1. Pull new images
docker compose pull

# 2. Recreate containers
docker compose up -d --force-recreate

# 3. Verify
docker compose ps
```

### Deploy Code Changes
```bash
# 1. Navigate to repo
cd /opt/qfieldcloud

# 2. Backup
cp .env .env.backup-$(date +%Y%m%d-%H%M%S)

# 3. Pull changes
git pull origin main
git submodule update --recursive

# 4. Rebuild and restart
docker compose down
docker compose up -d --build

# 5. Run migrations
docker compose exec app python manage.py migrate

# 6. Collect static files
docker compose exec app python manage.py collectstatic --noinput

# 7. Verify
docker compose logs app | tail -50
```

### Update nginx Configuration
```bash
# 1. Update config file
nano conf/nginx/config.d/your-config.conf

# 2. Test nginx config
docker compose exec nginx nginx -t

# 3. Reload nginx
docker compose exec nginx nginx -s reload

# Or restart nginx container
docker compose restart nginx
```

### Add/Update SSL Certificates
```bash
# Manual certbot renewal
docker compose run --rm certbot renew

# Or use Let's Encrypt automation script
./init_letsencrypt.sh

# Reload nginx to use new certs
docker compose restart nginx
```

## Emergency Procedures

### Complete System Restart
```bash
# 1. Stop all
docker compose down

# 2. Optional: Clear volumes (DANGEROUS - only if instructed)
# docker volume prune

# 3. Start fresh
docker compose up -d --build

# 4. Verify all services
docker compose ps
```

### Database Corruption Recovery
```bash
# 1. Stop app and workers
docker compose stop app worker_wrapper

# 2. Restore from backup
gunzip < backups/latest-backup.sql.gz | docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db

# 3. Restart services
docker compose start app worker_wrapper

# 4. Verify
docker compose exec app python manage.py check
```

### MinIO Storage Issues
```bash
# 1. Check MinIO is running
docker compose ps minio

# 2. Restart MinIO
docker compose restart minio

# 3. Verify connectivity
docker compose exec app curl http://172.17.0.1:8009/minio/health/live

# 4. Check MinIO console
# Browser: http://srv1083126.hstgr.cloud:8010
# Login: minioadmin / minioadmin
```

## Post-Deployment Verification

### Full System Check
```bash
# 1. All containers running
docker compose ps | grep -v "Up" | grep -v "NAME"
# Should return nothing (all containers Up)

# 2. API accessible
curl https://qfield.fibreflow.app/api/v1/status/

# 3. Admin panel accessible
curl -I https://qfield.fibreflow.app/admin/

# 4. Static files serving
curl -I https://qfield.fibreflow.app/staticfiles/favicon.ico

# 5. Database connections
docker compose exec app python manage.py dbshell -c "SELECT 1;"

# 6. MinIO accessible
curl -I http://172.17.0.1:8009/minio/health/live

# 7. Backup system operational
rclone ls backblaze:qfieldcloud-backups-velocityfibre | tail -5
```

### User Acceptance Testing
1. Login to admin panel: https://qfield.fibreflow.app/admin/
2. Create test project
3. Upload test file
4. Verify project status (should not be "failed")
5. Check MinIO console for uploaded file
6. Test QField mobile app sync

## Monitoring After Deployment

### First 30 Minutes
```bash
# Monitor logs continuously
docker compose logs -f app

# Watch for errors
docker compose logs -f app | grep -i error

# Monitor resource usage
docker stats
```

### First 24 Hours
- Check logs every few hours
- Monitor disk space: `df -h`
- Verify backups completed: Check backup logs
- Monitor user complaints/issues

### First Week
- Review weekly backup status
- Check for any recurring errors in logs
- Verify SSL certificate auto-renewal is scheduled
- Monitor overall system performance

## Deployment Best Practices

1. **Always backup** before making changes
2. **Test in staging** if possible (or use test project)
3. **Deploy during low-traffic periods**
4. **Communicate with users** before deployment
5. **Monitor logs** after deployment
6. **Keep rollback procedure ready**
7. **Document changes** made during deployment
8. **Verify backups** are working post-deployment
9. **Test critical paths** (login, upload, sync)
10. **Update documentation** if procedures change

## Troubleshooting Deployment Issues

### Containers Won't Start
```bash
# Check logs
docker compose logs

# Check specific service
docker compose logs app

# Check for port conflicts
netstat -tlnp | grep -E ":(80|443|8000|5432|8009)"

# Force recreate
docker compose up -d --force-recreate
```

### Static Files Not Loading After Deployment
```bash
# Recollect static files
docker compose exec app python manage.py collectstatic --noinput --clear

# Verify volume mount
docker compose exec app ls -la /usr/src/app/staticfiles/
docker compose exec nginx ls -la /usr/src/app/staticfiles/

# Restart nginx
docker compose restart nginx
```

### Database Migration Failures
```bash
# Check migration status
docker compose exec app python manage.py showmigrations

# Check for conflicts
docker compose exec app python manage.py migrate --check

# Try fake migration (caution!)
docker compose exec app python manage.py migrate --fake app_name migration_name

# Manual intervention may be needed - check logs
docker compose logs app
```

### SSL Certificate Issues After Deployment
```bash
# Check certificate expiry
openssl s_client -connect qfield.fibreflow.app:443 -servername qfield.fibreflow.app < /dev/null | openssl x509 -noout -dates

# Renew certificate
docker compose run --rm certbot renew

# Reload nginx
docker compose restart nginx
```

## Contact & Escalation

If deployment fails and rollback doesn't work:
1. Check logs: `docker compose logs`
2. Review docs: `/home/louisdup/VF/vps/hostinger/qfield/docs/TROUBLESHOOTING.md`
3. Contact Velocity Fibre team
4. Last resort: Restore from Backblaze B2 backup
