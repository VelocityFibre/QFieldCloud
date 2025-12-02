# QField Agent - Troubleshooting Database

**Common issues, symptoms, and solutions**

---

## Quick Reference

**New in 2025-11-26:** Check [docs/ERROR_LOG.md](../../ERROR_LOG.md) for historical errors with fixes and cross-reference index.

**Use the error log when:**
- You've seen this error before
- User reports a known symptom
- Looking for quick solutions

---

## Issue 1: User Can't Login from Mobile

### Symptoms
- User reports "Invalid credentials" on mobile app
- Or "Can't connect to server"
- Or "Authentication failed"

### Diagnosis Steps

1. **Verify user exists:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "cd /opt/qfieldcloud && docker compose exec -T app python manage.py shell << 'EOF'
   from qfieldcloud.core.models import Person
   user = Person.objects.filter(username='USERNAME').first()
   print(f'Exists: {user is not None}, Active: {user.is_active if user else False}')
   EOF
   "
   ```

2. **Test API authentication:**
   ```bash
   curl -X POST https://qfield.fibreflow.app/api/v1/auth/login/ \
     -H "Content-Type: application/json" \
     -d '{"username":"USERNAME","password":"PASSWORD"}'
   ```

3. **Check service status:**
   ```bash
   curl https://qfield.fibreflow.app/api/v1/status/
   ```

### Solutions

**If user doesn't exist:**
- User needs to be created by admin
- Provide list of similar usernames

**If credentials wrong:**
- Provide correct credentials from docs/ACCESS.md
- Username is case-sensitive
- Common passwords: velo2025, wianwian1

**If server URL wrong:**
- Must be exactly: https://qfield.fibreflow.app
- No trailing slash
- HTTPS not HTTP

**Mobile-specific issues:**
- Update QField app to latest
- Delete server and re-add
- Check device internet connection
- Try on different network (not VPN)

---

## Issue 2: OES Sync Stuck/Failing

### Symptoms
- Sync progress bar stuck at X%
- Sync times out
- Error in UI: "Sync failed"
- No connections extracted

### Diagnosis Steps

1. **Check PM2 status:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 status qfield-sync"
   ```

2. **Check logs:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "pm2 logs qfield-sync --lines 100 --nostream"
   ```

3. **Check if process hung:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "ps aux | grep extract_home_connections"
   ```

### Common Causes

**Excel file format issue:**
- File not .xlsx/.xls/.csv
- File corrupted
- Missing "Drop Number" column

**Python script timeout:**
- Extraction took > 5 minutes
- Database query slow
- Network issue

**API token invalid:**
- Token expired or wrong
- Location: /root/qfield-sync-ui/.env
- Test token validity

**Disk space full:**
- Check: `df -h`
- Clear old data files

### Solutions

**Restart service:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync"
```

**Kill hung process:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pkill -f extract_home_connections"
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync"
```

**Verify API token:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cat /root/qfield-sync-ui/.env | grep QFIELD_API_TOKEN"
```

**Clear old data:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /root/oes_sync/data && rm -f *_old_*.csv *_backup_*.csv"
```

---

## Issue 3: Poles Sync Fails

### Symptoms
- "Extraction failed" message
- "No poles found"
- "Database connection error"
- Layers not uploaded

### Diagnosis Steps

1. **Check Neon database connection:**
   ```bash
   python3 -c "import psycopg2; conn = psycopg2.connect(host='ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech', port=5432, database='neondb', user='neondb_owner', password='npg_ZmS1lhvnx9HW', sslmode='require'); print('✅ Connected'); conn.close()"
   ```

2. **Check extraction script:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "python3 /root/poles_sync/scripts/extract_poles.py"
   ```

3. **Check logs:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
     "pm2 logs qfield-sync | grep POLES"
   ```

### Common Causes

**Neon database unreachable:**
- Network connectivity
- Database credentials changed
- SSL certificate issue

**No Home projects found:**
- Projects renamed
- Database query wrong
- Wrong database

**Consolidation fails:**
- Invalid coordinates
- Memory issue
- Python dependency missing

**Upload fails:**
- QFieldCloud API issue
- Project doesn't exist
- File size too large

### Solutions

**Test database connection:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /root/poles_sync/scripts && python3 -c 'from extract_poles import connect_db; connect_db()'"
```

**Run extraction manually:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /root/poles_sync/scripts && python3 extract_poles.py"
```

**Check output files:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "ls -lh /root/poles_sync/data/poles_*_latest.*"
```

**Verify project exists:**
```bash
curl -s http://72.61.166.168:8080/api/projects | jq '.[] | select(.id=="PROJECT_ID")'  # PORT 8080 (Dec 1, 2025)
```

---

## Issue 4: Service Not Responding (Port 8080 - changed Dec 1, 2025)

### Symptoms
- http://72.61.166.168:8080 times out (sync modules - port changed Dec 1, 2025)
- "Connection refused"
- "Site can't be reached"

### Diagnosis Steps

1. **Check PM2:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 status qfield-sync"
   ```

2. **Check port listening:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "ss -tulpn | grep 8080"  # PORT 8080 (Dec 1, 2025)
   ```

3. **Check firewall:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "sudo ufw status"
   ```

4. **Check logs:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 logs qfield-sync --err --lines 50"
   ```

### Common Causes

**PM2 process crashed:**
- Check logs for error
- Memory issue
- Uncaught exception

**Port already in use:**
- Another process on 8080 (port changed from 3000 on Dec 1, 2025)
- Old process not killed

**Firewall blocking:**
- UFW enabled and port not allowed
- Hostinger firewall active

**Node.js error:**
- Syntax error in server.js
- Missing dependency
- Configuration error

### Solutions

**Restart PM2:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync"
```

**Kill process on port:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "kill -9 \$(lsof -t -i:8080)"  # PORT 8080 (Dec 1, 2025)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync"
```

**Check firewall:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "sudo ufw status"
# If active and blocking:
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "sudo ufw allow 8080/tcp"  # PORT 8080 (Dec 1, 2025)
```

**Start manually if PM2 lost:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /root/qfield-sync-ui && pm2 start server.js --name qfield-sync && pm2 save"
```

---

## Issue 5: API Returns 401 Errors

### Symptoms
- "Token authentication failed"
- "401 Unauthorized"
- Projects not loading in UI

### Diagnosis Steps

1. **Check token in .