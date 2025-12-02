# QField Agent Quick Reference

**Fast lookup guide for common operations**

---

## Invocation

```
qfield agent pls help with: [your request]
```

---

## Common Commands

### Service Management

**Check all services:**
```
qfield agent pls help with: checking service status
```

**Restart sync services:**
```
qfield agent pls help with: restarting sync services
```

**Check specific service:**
```
qfield agent pls help with: checking if OES sync is running
```

### User Issues

**Login troubleshooting:**
```
qfield agent pls help with: [username] can't login
```

**List all users:**
```
qfield agent pls help with: listing all users
```

**Password reset:**
```
qfield agent pls help with: resetting password for [username]
```

### Project Operations

**List projects:**
```
qfield agent pls help with: listing all projects
```

**Check project sync status:**
```
qfield agent pls help with: checking project [name] status
```

### Troubleshooting

**Service not responding:**
```
qfield agent pls help with: service not responding on port 8080
```

**Sync failure:**
```
qfield agent pls help with: OES/Poles sync failed
```

**API errors:**
```
qfield agent pls help with: API returning 401 errors
```

**Firewall lockout:**
```
qfield agent pls help with: emergency firewall recovery
```

### Deployment

**Theme update:**
```
qfield agent pls help with: deploying theme updates
```

**Code update:**
```
qfield agent pls help with: deploying Python script changes
```

**Configuration change:**
```
qfield agent pls help with: updating .env configuration
```

---

## Key Information

### Server Details
- **Hostname:** srv1083126.hstgr.cloud
- **IP:** 72.61.166.168
- **OS:** Ubuntu 24.04 LTS

### URLs
- **QFieldCloud:** https://qfield.fibreflow.app (or https://srv1083126.hstgr.cloud)
- **OES Sync:** http://72.61.166.168:8080/ ⚠️ PORT CHANGED (Dec 1, 2025)
- **Poles Sync:** http://72.61.166.168:8080/poles
- **Marketing Sync:** http://72.61.166.168:8080/marketing ✅ NEW (Dec 1, 2025)
- **Dokploy UI:** http://72.61.166.168:3000 ⚠️ NEW (Dec 1, 2025)

### SSH Access
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

### Main Users
- admin / velo2025
- Hein / velo2025
- Jaun / velo2025
- Wian / wianwian1

---

## Quick Diagnostics

### Check QFieldCloud API
```bash
curl https://qfield.fibreflow.app/api/v1/status/
```

### Check Sync Services
```bash
curl http://72.61.166.168:8080/api/health  # PORT 8080 (changed Dec 1, 2025)
```

### Check PM2
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 status"
```

### Check Docker
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose ps"
```

---

## Emergency Procedures

**Firewall Lockout:**
1. Open Hostinger control panel
2. Access web console
3. Run: `sudo ufw disable`
4. See: docs/deployment/EMERGENCY_RECOVERY.md

**Service Down:**
1. Check PM2: `pm2 status`
2. Restart: `pm2 restart qfield-sync`
3. Verify: `pm2 logs qfield-sync`

**Database Issues:**
1. Check Docker: `docker compose ps`
2. Check logs: `docker compose logs db`
3. Restart if needed: `docker compose restart db`

---

## Documentation Links

- **Agent Plan:** AGENT_PLAN.md
- **Main README:** README.md
- **Access Info:** docs/ACCESS.md
- **OES Sync:** docs/oes-sync/README.md
- **Poles Sync:** docs/poles-sync/README.md
- **Emergency Recovery:** docs/deployment/EMERGENCY_RECOVERY.md
- **Database Queries:** USEFUL_DB_QUERIES.sql

---

**For detailed help, invoke the agent with your specific request!**
