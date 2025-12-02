# QField VPS Monitoring Guide

**Proactive health checks and alerting**

---

## Daily Health Checks (5 minutes)

### Quick Morning Check

```bash
# Run this every morning:
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 << 'MORNING_CHECK'
echo "=== QField Morning Health Check - $(date) ==="
echo ""

# 1. Services Running
echo "✓ Services:"
docker ps --format "  {{.Names}}: {{.Status}}" | grep qfieldcloud | head -3
pm2 status qfield-sync | grep -o "online.*" || echo "  ⚠️ PM2 service issue"

# 2. Disk Space
DISK=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
echo "✓ Disk: ${DISK}% used"
[ $DISK -gt 80 ] && echo "  ⚠️ WARNING: Disk usage high!"

# 3. Memory
MEM=$(free | awk 'NR==2 {printf "%.0f", $3/$2*100}')
echo "✓ Memory: ${MEM}% used"
[ $MEM -gt 90 ] && echo "  ⚠️ WARNING: Memory pressure!"

# 4. API Health
API=$(curl -s -o /dev/null -w "%{http_code}" https://qfield.fibreflow.app/api/v1/status/ --max-time 5)
echo "✓ QFieldCloud API: $API"
[ "$API" != "200" ] && echo "  ⚠️ WARNING: API not responding!"

# 5. Sync Modules
SYNC=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/api/health --max-time 5)
echo "✓ Sync Modules: $SYNC"
[ "$SYNC" != "200" ] && echo "  ⚠️ WARNING: Sync modules not responding!"

echo ""
echo "=== Check Complete ==="
MORNING_CHECK
```

**Expected Output:**
```
✓ Services:
  qfieldcloud-app-1: Up X hours
  qfieldcloud-db-1: Up X days
  qfieldcloud-nginx-1: Up X days
  online
✓ Disk: 67% used
✓ Memory: 52% used
✓ QFieldCloud API: 200
✓ Sync Modules: 200
```

---

## Alert Thresholds

### Critical (Immediate Action)

| Metric | Threshold | Action |
|--------|-----------|--------|
| **API Down** | HTTP != 200 | Check services, restart if needed |
| **Disk > 90%** | Used > 90% | Clean up immediately, expand disk |
| **Memory > 95%** | Used > 95% | Restart services, investigate leak |
| **DB Not Responding** | Connection fails | Check DB container, restart if needed |
| **PM2 Service Down** | Status != online | Restart PM2, check logs |

### Warning (Check Within Hours)

| Metric | Threshold | Action |
|--------|-----------|--------|
| **Disk > 80%** | Used > 80% | Plan cleanup, monitor growth |
| **Memory > 85%** | Used > 85% | Monitor, identify heavy processes |
| **API Slow** | Response > 5s | Check worker load, DB performance |
| **Token Expired** | 401 errors | Regenerate API token |
| **Worker Errors** | Frequent crashes | Review logs, check jobs |

### Info (Monitor Trend)

| Metric | Threshold | Action |
|--------|-----------|--------|
| **Disk > 70%** | Used > 70% | Note trend, plan ahead |
| **Memory > 75%** | Used > 75% | Normal under load |
| **Slow Response** | Response > 2s | Monitor, optimize if persistent |
| **Log Size** | > 1GB | Rotate logs |

---

## Automated Monitoring Script

### Create Monitor Script

```bash
# On VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Create monitoring script
cat > /opt/qfield-monitor.sh << 'MONITOR_SCRIPT'
#!/bin/bash

# QField VPS Monitoring Script
# Run via cron every 15 minutes

LOG_FILE="/var/log/qfield-monitor.log"
ALERT_FILE="/tmp/qfield-alerts.txt"
DATE=$(date "+%Y-%m-%d %H:%M:%S")

# Initialize alert file
> $ALERT_FILE

# Function to log
log() {
    echo "[$DATE] $1" >> $LOG_FILE
}

# Function to alert
alert() {
    echo "[$DATE] ⚠️ ALERT: $1" >> $ALERT_FILE
    log "ALERT: $1"
}

# Check Disk Space
DISK_PCT=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $DISK_PCT -gt 90 ]; then
    alert "CRITICAL: Disk usage at ${DISK_PCT}%"
elif [ $DISK_PCT -gt 80 ]; then
    alert "WARNING: Disk usage at ${DISK_PCT}%"
fi
log "Disk: ${DISK_PCT}%"

# Check Memory
MEM_PCT=$(free | awk 'NR==2 {printf "%.0f", $3/$2*100}')
if [ $MEM_PCT -gt 95 ]; then
    alert "CRITICAL: Memory usage at ${MEM_PCT}%"
elif [ $MEM_PCT -gt 85 ]; then
    alert "WARNING: Memory usage at ${MEM_PCT}%"
fi
log "Memory: ${MEM_PCT}%"

# Check QFieldCloud API
API_CODE=$(curl -s -o /dev/null -w "%{http_code}" https://qfield.fibreflow.app/api/v1/status/ --max-time 10)
if [ "$API_CODE" != "200" ]; then
    alert "CRITICAL: QFieldCloud API returned ${API_CODE}"
fi
log "API: ${API_CODE}"

# Check Sync Modules
SYNC_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/api/health --max-time 10)
if [ "$SYNC_CODE" != "200" ]; then
    alert "CRITICAL: Sync modules returned ${SYNC_CODE}"
fi
log "Sync: ${SYNC_CODE}"

# Check PM2 Service
PM2_STATUS=$(pm2 jlist | jq -r '.[] | select(.name=="qfield-sync") | .pm2_env.status')
if [ "$PM2_STATUS" != "online" ]; then
    alert "CRITICAL: PM2 service status: ${PM2_STATUS}"
fi
log "PM2: ${PM2_STATUS}"

# Check Docker Services
DOCKER_DOWN=$(cd /opt/qfieldcloud && docker compose ps | grep -c "exited")
if [ $DOCKER_DOWN -gt 0 ]; then
    alert "WARNING: ${DOCKER_DOWN} Docker services are down"
fi
log "Docker services down: ${DOCKER_DOWN}"

# Send alerts if any
if [ -s $ALERT_FILE ]; then
    log "Sending alerts..."
    # Option 1: Email (if configured)
    # cat $ALERT_FILE | mail -s "QField VPS Alerts" admin@example.com

    # Option 2: Slack (if webhook configured)
    # curl -X POST -H 'Content-type: application/json' \
    #   --data "{\"text\":\"$(cat $ALERT_FILE)\"}" \
    #   YOUR_SLACK_WEBHOOK_URL

    # Option 3: Telegram (if bot configured)
    # curl -X POST "https://api.telegram.org/botYOUR_BOT_TOKEN/sendMessage" \
    #   -d "chat_id=YOUR_CHAT_ID" \
    #   -d "text=$(cat $ALERT_FILE)"

    # For now, just log
    log "Alerts logged to $ALERT_FILE"
fi

log "Monitor check complete"
MONITOR_SCRIPT

# Make executable
chmod +x /opt/qfield-monitor.sh

# Test run
/opt/qfield-monitor.sh
cat /var/log/qfield-monitor.log
```

### Setup Cron Job

```bash
# Add to crontab (runs every 15 minutes)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

crontab -e

# Add this line:
*/15 * * * * /opt/qfield-monitor.sh

# Verify
crontab -l
```

---

## Performance Metrics to Track

### Weekly Review (30 minutes)

```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 << 'WEEKLY_REVIEW'
echo "=== QField Weekly Performance Review ==="
echo ""

# 1. Disk Trend
echo "1. Disk Usage Trend:"
echo "   Current: $(df -h / | awk 'NR==2 {print $5}')"
echo "   Available: $(df -h / | awk 'NR==2 {print $4}')"
du -sh /opt/qfieldcloud/volumes/* 2>/dev/null | sort -rh | head -3
echo ""

# 2. Top Docker Consumers
echo "2. Top Docker Resource Consumers:"
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" | grep qfieldcloud | sort -k2 -rh | head -5
echo ""

# 3. Database Size
echo "3. Database Size:"
docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db -c \
  "SELECT pg_size_pretty(pg_database_size('qfieldcloud_db')) as size;"
echo ""

# 4. PM2 Stats
echo "4. Sync Service Stats:"
pm2 show qfield-sync | grep -E "uptime|restarts|memory"
echo ""

# 5. Recent Errors (last 7 days)
echo "5. Recent Error Count:"
pm2 logs qfield-sync --lines 5000 --nostream | grep -c "Error" || echo "0"
echo ""

# 6. API Response Times
echo "6. API Response Time:"
time curl -s https://qfield.fibreflow.app/api/v1/status/ > /dev/null 2>&1
echo ""

# 7. User Activity
echo "7. Active Users (last 7 days):"
docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db -c \
  "SELECT COUNT(DISTINCT username) FROM core_person WHERE last_login > NOW() - INTERVAL '7 days';"
echo ""

echo "=== Review Complete ==="
WEEKLY_REVIEW
```

---

## Incident Response Checklist

### Service Down Scenario

**Symptoms:** QFieldCloud not accessible

**Response:**
```bash
# 1. Quick status
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose ps"

# 2. Check specific service
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose logs app --tail=50"

# 3. Restart if needed
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose restart app"

# 4. Verify fix
curl https://qfield.fibreflow.app/api/v1/status/

# 5. Document in log
# Create incident report
```

### Sync Modules Down Scenario

**Symptoms:** Sync UIs not accessible on port 8080

**Response:**
```bash
# 1. Check PM2
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 status qfield-sync"

# 2. Check logs
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 logs qfield-sync --err --lines 50 --nostream"

# 3. Restart
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync"

# 4. Verify
curl http://72.61.166.168:8080/api/health

# 5. If still failing, check port
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "lsof -i :8080"
```

### Disk Space Critical

**Symptoms:** Disk > 90%

**Response:**
```bash
# 1. Identify large files
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "du -sh /* 2>/dev/null | sort -rh | head -10"

# 2. Check Docker volumes
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker system df"

# 3. Clean Docker (safe)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "docker system prune -f"

# 4. Check logs
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "du -sh /var/log/* | sort -rh | head -10"

# 5. Rotate logs if needed
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "journalctl --vacuum-time=7d"

# 6. Monitor improvement
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "df -h /"
```

---

## Grafana Dashboard (Future)

### Recommended Metrics

**System:**
- CPU usage per container
- Memory usage per container
- Disk usage trend
- Network throughput

**Application:**
- API response times
- Request count per endpoint
- Error rate
- Active users

**Services:**
- PM2 uptime
- Docker container health
- Database connections
- Worker queue length

**Business:**
- Projects created per day
- Files uploaded per day
- Sync operations per day
- User activity

---

## Log Rotation

```bash
# Configure log rotation
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

cat > /etc/logrotate.d/qfield << 'LOGROTATE'
/var/log/qfield-monitor.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 0644 root root
}

/opt/qfieldcloud/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0644 root root
}
LOGROTATE

# Test logrotate
logrotate -d /etc/logrotate.d/qfield
```

---

## Backup Verification

```bash
# Check latest backup
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "rclone ls backblaze:qfieldcloud-backups-velocityfibre | tail -3"

# Verify backup size (should be > 100MB)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 'rclone size backblaze:qfieldcloud-backups-velocityfibre/$(date +%Y/%m/%d)'

# Test backup restoration (dry run)
# ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "rclone copy backblaze:qfieldcloud-backups-velocityfibre/LATEST /tmp/restore-test --dry-run"
```

---

## Monthly Maintenance Tasks

**First Monday of each month:**

1. ✅ Review resource trends
2. ✅ Update Docker images (test environment first)
3. ✅ Clean up old files (>90 days)
4. ✅ Verify backups are working
5. ✅ Check SSL certificate expiry
6. ✅ Review user accounts (remove inactive)
7. ✅ Update API tokens if needed
8. ✅ Review error logs for patterns
9. ✅ Test disaster recovery procedure
10. ✅ Document any configuration changes

---

**Monitoring Guide Version:** 1.0
**Last Updated:** December 1, 2025
**Next Review:** January 1, 2026
