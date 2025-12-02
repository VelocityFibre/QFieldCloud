# Production Safety Guide

**Last Updated:** December 1, 2025

---

## ⛔ CRITICAL WARNING ⛔

**PRODUCTION QFieldCloud is LIVE and IN USE by field teams daily.**

Any disruption to production service affects:
- 10+ field technicians collecting data
- 100+ active projects
- Real-time synchronization with mobile devices
- Business-critical operations

**ALWAYS work in the test instance unless explicitly authorized for production changes.**

---

## Production vs Test: Quick Reference

| Aspect | Production (DO NOT TOUCH) | Test (Safe) |
|--------|--------------------------|-------------|
| **Location** | `/opt/qfieldcloud/` | `/opt/qfieldcloud-test/` |
| **URL** | https://qfield.fibreflow.app | http://72.61.166.168:8082/ |
| **Status** | LIVE - CRITICAL | Testing/Development |
| **Container Prefix** | `qfieldcloud-*` | `qfieldcloud-test-*` |
| **Network** | `qfieldcloud_default` | `qfieldcloud-test_default` |
| **Database Port** | 5433 (external) | Internal only |
| **MinIO Ports** | 8009-8010 | 18009-18010 |
| **App Port** | Behind Traefik (80/443) | 8082 (direct) |
| **Data** | REAL - Field team data | TEST - Disposable |
| **Can Restart?** | ⛔ NO - Get approval | ✅ YES - Anytime |
| **Can Modify?** | ⛔ NO - Get approval | ✅ YES - Freely |
| **Can Delete?** | ⛔ NEVER | ✅ YES - If needed |

---

## Safety Checklist (Use EVERY Time)

Before running ANY Docker or QFieldCloud command:

- [ ] **Check current directory:**
  ```bash
  pwd
  # Should show: /opt/qfieldcloud-test/ (for test work)
  # Should NOT be: /opt/qfieldcloud/ (production)
  ```

- [ ] **Verify container names:**
  ```bash
  docker ps | grep qfieldcloud
  # Production containers: qfieldcloud-app-1, qfieldcloud-db-1
  # Test containers: qfieldcloud-test-app-1, qfieldcloud-test-db-1
  ```

- [ ] **Check which compose file:**
  ```bash
  head -1 docker-compose.yml
  # If in doubt, look for COMPOSE_PROJECT_NAME in .env
  ```

- [ ] **Verify production is online:**
  ```bash
  curl -s -o /dev/null -w "%{http_code}" https://qfield.fibreflow.app/api/v1/status/
  # Should return: 200
  ```

- [ ] **If unsure, ASK THE USER for confirmation**

---

## Danger Zones (NEVER Do These in Production)

### ⛔ NEVER Run These Commands in /opt/qfieldcloud/

```bash
# DANGEROUS - DO NOT RUN IN PRODUCTION
docker compose down                    # Stops all production services
docker compose restart                 # Restarts production
docker compose up -d --force-recreate  # Recreates containers
docker volume rm                       # Deletes data volumes
docker compose exec app python manage.py migrate  # Database changes
rm -rf *                               # Obviously destructive
```

### ⛔ NEVER Modify These Production Files

- `/opt/qfieldcloud/docker-compose.yml` - Production service definitions
- `/opt/qfieldcloud/.env` - Production environment variables
- `/opt/qfieldcloud/docker-compose.override.prod.yml` - Production overrides
- Any files in `/opt/qfieldcloud/conf/` - Production configuration

### ⛔ NEVER Touch These Production Resources

- Containers: `qfieldcloud-app-1`, `qfieldcloud-db-1`, etc.
- Volumes: `qfieldcloud_db_data`, `qfieldcloud_static_volume`, etc.
- Network: `qfieldcloud_default`
- Database: Port 5433 (contains real field data)

---

## Safe Operations (Test Instance Only)

### ✅ SAFE to Do in /opt/qfieldcloud-test/

```bash
# All safe in test directory
cd /opt/qfieldcloud-test/

docker compose down                    # ✅ Safe
docker compose up -d                   # ✅ Safe
docker compose restart                 # ✅ Safe
docker compose exec app python manage.py migrate  # ✅ Safe
docker volume rm qfieldcloud-test_*    # ✅ Safe (test data only)

# Modify test files
vim docker-compose.yml                 # ✅ Safe
vim .env                               # ✅ Safe
```

### Test Instance Recovery

If you break the test instance, you can easily rebuild:

```bash
# Complete test cleanup
cd /opt/qfieldcloud-test
docker compose down -v  # Remove containers and volumes
docker volume prune -f  # Clean up orphaned volumes

# Rebuild from scratch (if needed)
docker compose up -d
docker compose exec app python manage.py migrate
docker compose exec app python manage.py createsuperuser
```

---

## Emergency Procedures

### If Production Goes Down

1. **DO NOT PANIC**
2. **Check production status:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168
   cd /opt/qfieldcloud
   docker compose ps
   ```

3. **Check logs:**
   ```bash
   docker compose logs --tail=100 app
   docker compose logs --tail=100 nginx
   docker compose logs --tail=100 db
   ```

4. **If containers are stopped:**
   ```bash
   # Restart production (ONLY if truly needed)
   docker compose up -d
   ```

5. **Verify recovery:**
   ```bash
   curl https://qfield.fibreflow.app/api/v1/status/
   ```

6. **Notify user immediately**

### If You Accidentally Touched Production

1. **STOP immediately**
2. **Check what changed:**
   ```bash
   cd /opt/qfieldcloud
   git diff  # If tracked in git
   docker compose ps  # Check service status
   ```

3. **Verify production is still working:**
   ```bash
   curl https://qfield.fibreflow.app/api/v1/status/
   ```

4. **Inform user immediately with details:**
   - What command was run
   - In which directory
   - Current status of production
   - Any errors observed

---

## Production Maintenance (Requires User Approval)

These operations are sometimes necessary but require explicit user approval:

### Database Backups (Safe)
```bash
# Read-only operation - safe
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
./backup.sh  # Uses existing backup script
```

### View Logs (Safe)
```bash
# Read-only operation - safe
docker compose logs -f app
docker compose logs -f nginx
```

### Check Status (Safe)
```bash
# Read-only operations - safe
docker compose ps
docker stats
curl https://qfield.fibreflow.app/api/v1/status/
```

### Database Queries (Caution)
```bash
# READ-ONLY queries are safe
docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT COUNT(*) FROM core_project;"

# WRITE queries require approval
# DO NOT run UPDATE, DELETE, INSERT, DROP without explicit approval
```

---

## Port Reference (Avoid Conflicts)

### Production Ports (DO NOT USE)
- `80, 443` - Traefik (reverse proxy for production)
- `5433` - PostgreSQL (production database external port)
- `8009-8010` - MinIO (production file storage)
- `8080` - Sync modules (OES, Poles, Marketing)
- `3000` - Dokploy UI

### Test Ports (Available)
- `8082` - Test QFieldCloud app (currently in use)
- `8081, 8444` - Test nginx (disabled, can be used)
- `15432` - Test PostgreSQL external (if needed)
- `18009-18010` - Test MinIO (currently in use)
- `15025` - Test SMTP4Dev

### Available Ports for New Services
- `8083-8099` - Available
- `9000-9999` - Available
- `10000+` - Available

---

## Directory Structure Reference

```
VPS: /root/ or /opt/
├── /opt/qfieldcloud/              ⛔ PRODUCTION - DO NOT TOUCH
│   ├── docker-compose.yml
│   ├── docker-compose.override.prod.yml
│   ├── .env
│   ├── conf/
│   │   ├── nginx/
│   │   └── traefik/
│   └── [production data]
│
├── /opt/qfieldcloud-test/         ✅ TEST - SAFE TO MODIFY
│   ├── docker-compose.yml
│   ├── .env
│   └── [test data]
│
├── /root/qfield-sync-ui/          ✅ SAFE - Sync modules
│   ├── integrated-server.js
│   └── [sync UI files]
│
├── /root/oes_sync/                ✅ SAFE - OES scripts
│   └── scripts/
│
├── /root/poles-sync-ui/           ✅ SAFE - Poles scripts
│   └── scripts/
│
└── /root/marketing_sync/          ✅ SAFE - Marketing scripts
    └── scripts/
```

---

## Common Mistakes to Avoid

### ❌ Mistake 1: Wrong Directory
```bash
# WRONG - In production directory
cd /opt/qfieldcloud
docker compose restart  # ⛔ DANGEROUS

# CORRECT - In test directory
cd /opt/qfieldcloud-test
docker compose restart  # ✅ SAFE
```

### ❌ Mistake 2: Wrong Container Names
```bash
# WRONG - Targeting production container
docker restart qfieldcloud-app-1  # ⛔ DANGEROUS

# CORRECT - Targeting test container
docker restart qfieldcloud-test-app-1  # ✅ SAFE
```

### ❌ Mistake 3: Assuming Test When It's Production
```bash
# WRONG - Not checking first
docker compose down  # Could be in either directory!

# CORRECT - Always verify first
pwd  # Check directory
docker ps | grep qfieldcloud  # Check container names
docker compose down  # Only if in test directory
```

### ❌ Mistake 4: Using Wrong Port
```bash
# WRONG - Testing against production URL
curl https://qfield.fibreflow.app/api/v1/...  # ⛔ Production

# CORRECT - Test against test instance
curl http://72.61.166.168:8082/api/v1/...  # ✅ Test
```

---

## Testing New Features

**Always use this workflow:**

1. **Develop and test locally first** (if possible)
2. **Deploy to test instance:**
   ```bash
   cd /opt/qfieldcloud-test/
   # Make changes
   docker compose up -d
   # Test thoroughly
   ```

3. **Validate test instance:**
   - Check logs for errors
   - Test all affected endpoints
   - Verify no breaking changes

4. **Document changes:**
   - What was changed
   - Why it was changed
   - Testing performed
   - Rollback plan

5. **Get user approval for production**

6. **Plan production deployment:**
   - Schedule during low-usage time
   - Have rollback plan ready
   - Communicate with field teams

7. **Deploy to production carefully:**
   ```bash
   cd /opt/qfieldcloud/
   # Make approved changes with user present
   docker compose up -d
   # Monitor closely
   ```

8. **Verify production:**
   ```bash
   curl https://qfield.fibreflow.app/api/v1/status/
   # Check logs
   # Test critical functionality
   ```

---

## Summary: Golden Rules

1. **NEVER touch `/opt/qfieldcloud/` without explicit user approval**
2. **ALWAYS verify which directory you're in before running commands**
3. **ALWAYS check container names before operations**
4. **ALWAYS test in `/opt/qfieldcloud-test/` first**
5. **ALWAYS verify production is still online after any work**
6. **WHEN IN DOUBT, ASK THE USER**

---

## Quick Command Reference

### Safety Check (Run Before Any Work)
```bash
# 1. Check where you are
pwd

# 2. Check what's running
docker ps | grep qfieldcloud

# 3. Verify production is safe
curl -s -o /dev/null -w "%{http_code}" https://qfield.fibreflow.app/api/v1/status/

# 4. If all clear, proceed with test work only
cd /opt/qfieldcloud-test/
```

### Production Status Check (Always Safe)
```bash
# Check production from anywhere
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose ps"
curl https://qfield.fibreflow.app/api/v1/status/
```

### Test Instance Operations (Safe)
```bash
# Work safely in test
cd /opt/qfieldcloud-test/
docker compose ps
docker compose logs -f app
docker compose restart app
docker compose exec app python manage.py shell
```

---

**Remember: Production is CRITICAL. When in doubt, ask the user first!**
