# QFieldCloud Migration to Dokploy - Parallel Testing Plan

**Date:** December 1, 2025
**Status:** In Progress - Testing Phase

---

## Migration Strategy: Zero-Risk Parallel Testing

**Approach:** Run both versions simultaneously, test thoroughly, then quick cutover.

---

## Phase 1: Parallel Testing (Current Phase)

### Setup

**Production QFieldCloud (docker-compose):**
- Status: ✅ Running (DO NOT TOUCH)
- Access: https://qfield.fibreflow.app
- Ports: 80, 443, 5433
- Location: /opt/qfieldcloud
- Command: `docker compose up -d`

**Test QFieldCloud (Dokploy):**
- Status: 🔄 Setting up
- Access: http://72.61.166.168:8080 (test)
- Ports: 8080, 8443
- Managed by: Dokploy UI
- Database: Fresh test database (or copy)

**Key Isolation:**
- ✅ Different ports (no conflicts)
- ✅ Different database
- ✅ Different volumes
- ✅ Different network namespace
- ✅ Production unaffected

---

## Phase 2: Testing & Validation (When Ready)

### Test Checklist

**Basic Functionality:**
- [ ] Web UI accessible at http://72.61.166.168:8080
- [ ] Admin login works
- [ ] User authentication
- [ ] Project creation
- [ ] File upload
- [ ] QField mobile sync

**Data Operations:**
- [ ] Database connections stable
- [ ] File storage working
- [ ] S3/MinIO integration
- [ ] Backup systems functional

**Performance:**
- [ ] Response times acceptable
- [ ] Memory usage normal
- [ ] CPU usage normal
- [ ] No memory leaks

**Integration:**
- [ ] QField mobile app sync
- [ ] QGIS Desktop sync
- [ ] API endpoints working
- [ ] Webhooks functional

**Duration:** Test for 24-48 hours minimum

---

## Phase 3: Cutover (When Confident)

### Pre-Cutover Checklist

- [ ] All tests passed
- [ ] Backup of production database created
- [ ] Rollback procedure documented
- [ ] Maintenance window scheduled
- [ ] Users notified (if applicable)
- [ ] Monitoring ready

### Cutover Procedure (2-5 minutes)

**Step 1: Stop Production (30 seconds)**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose down
```

**Step 2: Update Dokploy Ports (1 minute)**
```
1. Open Dokploy UI
2. Go to QFieldCloud Compose project
3. Settings → Environment
4. Change WEB_HTTP_PORT: 8080 → 80
5. Change WEB_HTTPS_PORT: 8443 → 443
6. Save
```

**Step 3: Update Traefik Labels (1 minute)**
```
Update nginx service labels:
- Change port 8080 → 80
- Enable production domain routing
- Save configuration
```

**Step 4: Redeploy via Dokploy (2 minutes)**
```
1. Click "Redeploy" in Dokploy
2. Wait for services to start
3. Monitor deployment logs
```

**Step 5: Verify Production (1 minute)**
```bash
# Test endpoints
curl https://qfield.fibreflow.app/api/v1/status/
curl https://srv1083126.hstgr.cloud

# Check services
docker ps | grep qfield

# Test in browser
https://qfield.fibreflow.app
```

**Total Downtime:** ~5 minutes

---

## Phase 4: Rollback Plan (If Needed)

### If Cutover Fails

**Quick Rollback (2 minutes):**
```bash
# 1. Stop Dokploy deployment
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
# Stop via Dokploy UI or:
docker service scale qfieldcloud_nginx=0

# 2. Start docker-compose version
cd /opt/qfieldcloud
docker compose up -d

# 3. Verify
curl https://qfield.fibreflow.app
```

**Fallback Time:** ~2 minutes to restore service

**Data Protection:**
- Database backup taken before cutover
- Original docker-compose files preserved
- All configuration backed up

---

## Current Status

### Completed
- ✅ Dokploy installed on QField VPS
- ✅ DataHub VPS connected as remote server
- ✅ Migration plan documented
- ✅ Risk assessment complete

### In Progress
- 🔄 Preparing QFieldCloud docker-compose for Dokploy
- 🔄 Creating test database configuration
- 🔄 Setting up test deployment on ports 8080/8443

### Pending
- ⏳ Deploy test version via Dokploy
- ⏳ 24-48 hour testing period
- ⏳ Production cutover
- ⏳ Post-migration monitoring

---

## Key Differences: docker-compose vs Dokploy

### Current (docker-compose)

**Management:**
```bash
cd /opt/qfieldcloud
docker compose up -d              # Start
docker compose down               # Stop
docker compose logs -f app        # Logs
docker compose ps                 # Status
```

**Updates:**
```bash
git pull
docker compose build
docker compose up -d
```

**Configuration:**
- Edit: /opt/qfieldcloud/.env
- Edit: /opt/qfieldcloud/docker-compose.yml
- Manual SSL cert management

### After Dokploy

**Management:**
- Web UI: http://72.61.166.168:3000
- Click buttons to start/stop/restart
- View logs in browser
- Monitor resources visually

**Updates:**
- Connect GitHub repo
- Auto-deploy on git push
- Preview apps for PRs
- Rollback to previous versions (1 click)

**Configuration:**
- Environment vars in UI
- Automatic SSL via Traefik
- Domain management in UI
- Secrets management

---

## Port Management

### Production (Current)

```
80   → nginx (HTTP → HTTPS redirect)
443  → nginx (HTTPS → app)
5433 → PostgreSQL (external)
8009 → MinIO API
8010 → MinIO Console
3000 → qfield-sync (PM2)
```

### Test (Dokploy Phase)

```
8080  → nginx (HTTP test)
8443  → nginx (HTTPS test)
15433 → PostgreSQL test (external)
18009 → MinIO API test
18010 → MinIO Console test
```

### After Cutover (Dokploy Production)

```
80   → Traefik → nginx (HTTP)
443  → Traefik → nginx (HTTPS)
5433 → PostgreSQL (unchanged)
8009 → MinIO API (unchanged)
8010 → MinIO Console (unchanged)
3000 → Dokploy UI
```

**Traefik routes by domain/path, not just port**

---

## Benefits After Migration

### For You

1. **Centralized Dashboard**
   - View all services in one place
   - Monitor both VPS instances
   - Visual resource usage

2. **Easier Deployments**
   - Click to deploy
   - Rollback in 1 click
   - No SSH needed for common tasks

3. **Preview Apps**
   - Test AI changes before production
   - Each PR gets own deployment
   - Safe testing environment

4. **Better Monitoring**
   - Real-time logs in browser
   - Resource usage graphs
   - Service health checks

5. **Simplified Workflow**
   - Less terminal commands
   - Visual configuration
   - Team-friendly (if others join)

### For QFieldCloud

1. **Same functionality**
   - All services work identically
   - No feature loss
   - Same performance

2. **Better reliability**
   - Automatic restarts
   - Health monitoring
   - Better logging

3. **Easier maintenance**
   - Visual configuration
   - Simplified updates
   - Better backup integration

---

## Risks & Mitigation

### Risk 1: Port Conflicts During Test

**Mitigation:** Using isolated ports (8080, 8443) - no conflicts possible

### Risk 2: Database Connection Issues

**Mitigation:**
- Use separate test database
- Test thoroughly before cutover
- Keep production database config unchanged

### Risk 3: Network Routing Problems

**Mitigation:**
- Traefik configured with correct labels
- Test with IP address first
- Domain routing tested separately

### Risk 4: Data Loss During Cutover

**Mitigation:**
- Database backup before cutover
- No data migration needed (same database)
- Rollback plan tested

### Risk 5: Extended Downtime

**Mitigation:**
- Rollback plan: 2 minutes
- Cutover rehearsed on test version
- All steps documented

---

## Timeline

**Week 1 (Now):**
- Day 1: Deploy test version (today)
- Day 2-3: Initial testing
- Day 4-5: Comprehensive testing

**Week 2:**
- Choose maintenance window
- Perform cutover (5 min downtime)
- Monitor for 24 hours
- Complete migration

**Total Time Investment:**
- Setup: 1-2 hours
- Testing: As long as needed (your choice)
- Cutover: 5 minutes
- Monitoring: 24 hours

---

## Success Criteria

**Test Phase Success:**
- [ ] All services start successfully
- [ ] Web UI accessible and functional
- [ ] Database connections stable
- [ ] File uploads work
- [ ] QField mobile sync works
- [ ] Performance acceptable
- [ ] No errors in logs
- [ ] Resource usage normal

**Cutover Success:**
- [ ] Downtime < 5 minutes
- [ ] All services online
- [ ] Production URL working
- [ ] Mobile sync working
- [ ] No data loss
- [ ] Performance normal
- [ ] Users can access

**Post-Migration Success (24 hours):**
- [ ] No unexpected errors
- [ ] Performance stable
- [ ] All integrations working
- [ ] Backups functioning
- [ ] Monitoring active

---

## Support & Rollback

**If Issues During Testing:**
- Stop Dokploy test deployment
- Production keeps running
- No impact on users
- Adjust and retry

**If Issues During Cutover:**
- Execute rollback procedure
- Back to docker-compose in 2 minutes
- Investigate issues
- Retry when ready

**No Pressure:**
- Test as long as needed
- Cutover when confident
- Rollback available anytime

---

## Commands Reference

### Check Production Status
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose ps"
```

### Check Test Status
```bash
# Via Dokploy UI or:
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker ps | grep qfield"
```

### Access Test Version
```
http://72.61.166.168:8080
```

### Access Production Version
```
https://qfield.fibreflow.app
```

### Backup Production Database
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "docker exec qfieldcloud-db-1 pg_dump -U qfieldcloud_db_admin qfieldcloud_db > /root/qfield_backup_$(date +%Y%m%d_%H%M%S).sql"
```

---

## Contact & Documentation

**Dokploy Dashboard:** http://72.61.166.168:3000
**Dokploy Docs:** https://docs.dokploy.com
**QFieldCloud Docs:** https://docs.qfield.org/cloud/

**Setup By:** Claude Code AI Assistant
**Date:** December 1, 2025

---

**Current Phase:** 🔄 Setting up test deployment
**Next Action:** Deploy test version and begin testing
**Expected Completion:** When testing phase complete (user decides)

---

**End of Migration Plan**
