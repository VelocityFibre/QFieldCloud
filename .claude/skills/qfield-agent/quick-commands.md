# Quick Commands Reference

**One-line commands for fast operations**

---

## Service Status

```bash
# Quick health check (all services)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 'docker ps --format "table {{.Names}}\t{{.Status}}" | grep qfieldcloud; pm2 status qfield-sync | grep -E "qfield-sync|online"; curl -s -o /dev/null -w "QFieldCloud: %{http_code}\n" https://qfield.fibreflow.app/api/v1/status/; curl -s -o /dev/null -w "Sync Modules: %{http_code}\n" http://localhost:8080/api/health'

# Docker services only
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose ps"

# Sync modules only
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 status qfield-sync"

# API quick test
curl -s https://qfield.fibreflow.app/api/v1/status/ | jq '.database, .storage'
```

---

## Service Restarts

```bash
# Restart sync modules (PORT 8080)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync && sleep 3 && pm2 status qfield-sync"

# Restart QFieldCloud app
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose restart app"

# Restart all QFieldCloud services
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose restart"

# Restart nginx (after config changes)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose restart nginx"
```

---

## Logs

```bash
# Sync module logs (real-time)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 logs qfield-sync --lines 50"

# Sync module logs (errors only)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 logs qfield-sync --err --lines 50 --nostream"

# QFieldCloud app logs
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose logs app --tail=50 -f"

# Database logs
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose logs db --tail=50"

# Nginx logs
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose logs nginx --tail=50"
```

---

## Database Queries

```bash
# List all users
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db -c 'SELECT username, email, is_active FROM core_person ORDER BY username;'"

# List all projects
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db -c 'SELECT id, name, owner_id FROM core_project ORDER BY name;'"

# Check recent jobs
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db -c \"SELECT type, status, created_at FROM core_job ORDER BY created_at DESC LIMIT 10;\""

# Check user by username
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db -c \"SELECT username, email, is_active, last_login FROM core_person WHERE username='Hein';\""
```

---

## Resource Monitoring

```bash
# Disk usage
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "df -h | grep -E 'Filesystem|/dev/'"

# Memory usage
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "free -h"

# Docker stats (one-time)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' | grep qfieldcloud"

# Port listeners
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "ss -tulpn | grep -E ':(80|443|3000|5433|8080)\s'"
```

---

## Sync Module Operations

```bash
# Test OES Sync UI
curl -s -o /dev/null -w "Status: %{http_code}, Time: %{time_total}s\n" http://72.61.166.168:8080/

# Test Poles Sync UI
curl -s -o /dev/null -w "Status: %{http_code}, Time: %{time_total}s\n" http://72.61.166.168:8080/poles

# Test Marketing Sync UI
curl -s -o /dev/null -w "Status: %{http_code}, Time: %{time_total}s\n" http://72.61.166.168:8080/marketing

# Check sync status
curl -s http://72.61.166.168:8080/api/health | jq

# List projects (via sync API)
curl -s http://72.61.166.168:8080/api/projects | jq 'length'
```

---

## Emergency Operations

```bash
# Kill process on port 8080 (if hung)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "kill -9 \$(lsof -t -i:8080) && pm2 restart qfield-sync"

# Check if SSH is working (from outside)
ping -c 3 72.61.166.168

# Disable firewall (EMERGENCY - via web console only)
# sudo ufw disable

# Force restart all QFieldCloud
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose down && docker compose up -d"
```

---

## Dokploy Operations (NEW - Dec 1, 2025)

```bash
# Check Dokploy services
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker ps | grep dokploy"

# Dokploy UI status
curl -s -o /dev/null -w "Dokploy UI: %{http_code}\n" http://72.61.166.168:3000

# Check Traefik (reverse proxy)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker ps | grep traefik"
```

---

## File Operations

```bash
# Check Marketing sync data
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "ls -lh /root/marketing_sync/data/ | tail -5"

# Check OES sync data
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "ls -lh /root/oes_sync/data/ | tail -5"

# Check Poles sync data
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "ls -lh /root/poles-sync-ui/data/ | tail -5"

# Check sync server files
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "ls -lh /root/qfield-sync-ui/public/*.html"
```

---

## API Token Management

```bash
# Check if token is set
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "grep QFIELD_API_TOKEN /root/qfield-sync-ui/.env | head -c 50"

# Test token validity
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 'TOKEN=$(grep QFIELD_API_TOKEN /root/qfield-sync-ui/.env | cut -d= -f2); curl -s -H "Authorization: Token $TOKEN" https://qfield.fibreflow.app/api/v1/projects/ -k -o /dev/null -w "Token Status: %{http_code}\n"'

# Update token (interactive)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "nano /root/qfield-sync-ui/.env"
```

---

## Performance Checks

```bash
# Check nginx compression
curl -s -H "Accept-Encoding: gzip" -I https://qfield.fibreflow.app/api/v1/status/ | grep -i "content-encoding"

# Check cache status
curl -s -I https://qfield.fibreflow.app/api/v1/status/ | grep -i "x-cache-status"

# Measure response time
time curl -s https://qfield.fibreflow.app/api/v1/status/ > /dev/null
```

---

## All-in-One Health Check

```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 << 'HEALTHCHECK'
echo "=== QField VPS Health Check ==="
echo ""
echo "1. Docker Services:"
cd /opt/qfieldcloud && docker compose ps --format "table {{.Name}}\t{{.Status}}" | head -6
echo ""
echo "2. Sync Modules (PORT 8080):"
pm2 status qfield-sync | grep -E "qfield-sync|online"
echo ""
echo "3. Disk Usage:"
df -h | grep -E "Filesystem|/dev/sda"
echo ""
echo "4. Memory:"
free -h | grep -E "Mem:"
echo ""
echo "5. API Health:"
curl -s https://qfield.fibreflow.app/api/v1/status/ | jq -r '"Database: " + .database + " | Storage: " + .storage' 2>/dev/null || echo "API check failed"
echo ""
echo "6. Sync Health (PORT 8080):"
curl -s http://localhost:8080/api/health | jq -r '.service + " v" + .version' 2>/dev/null || echo "Sync check failed"
echo ""
echo "=== Health Check Complete ==="
HEALTHCHECK
```

---

## Cheat Sheet

**Most Common Operations:**

| Task | Command |
|------|---------|
| Quick status | `ssh ... "pm2 status; docker compose ps"` |
| Restart sync | `ssh ... "pm2 restart qfield-sync"` |
| View logs | `ssh ... "pm2 logs qfield-sync --lines 20"` |
| Check disk | `ssh ... "df -h"` |
| Test API | `curl https://qfield.fibreflow.app/api/v1/status/` |
| Sync UI | http://72.61.166.168:8080/ (OES, /poles, /marketing) |

**Port Reference (Dec 1, 2025):**
- 80/443: Traefik → QFieldCloud
- 3000: Dokploy UI
- 8080: Sync modules ⚠️ (changed from 3000)
- 5433: PostgreSQL

---

**SSH Shortcut:** Add to `~/.ssh/config`:
```
Host qfield-vps
    HostName 72.61.166.168
    User root
    IdentityFile ~/.ssh/qfield_vps
```

Then use: `ssh qfield-vps "pm2 status"`

---

**Last Updated:** December 1, 2025
**Agent Version:** 1.1
