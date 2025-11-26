# Poles Sync Module - Quick Deployment Guide

**Time Required:** 5-10 minutes
**Skill Level:** Basic Linux command line

---

## ⚡ Quick Start (Copy & Paste)

```bash
# Navigate to project directory
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui

# Install Node.js dependencies
npm install

# Create logs directory
mkdir -p logs

# Create data directory
mkdir -p data

# Make scripts executable (already done, but just in case)
chmod +x scripts/*.py sync-wrapper.sh

# Start with PM2
pm2 start ecosystem.config.js

# Save PM2 configuration
pm2 save

# Verify deployment
pm2 list
curl http://localhost:3001/health
```

**Expected Output:**
- PM2 shows "poles-sync" with status "online"
- curl returns `{"success":true,"service":"poles-sync-ui",...}`

---

## 🌐 Access the UI

Open in your browser:
```
http://72.61.166.168:3001
```

You should see:
- 🏗️ Poles Sync Module interface
- Project dropdown populated with QFieldCloud projects
- "Start Poles Sync" button
- Status counters showing Home projects count

---

## 🧪 Test the Sync

1. **Select a test project** from the dropdown
   - Recommended: Use a test/sandbox project first
   - Don't use production projects until verified

2. **Click "Start Poles Sync"**
   - Progress bar will appear
   - Logs will show extraction progress
   - Should complete in 30-60 seconds

3. **Verify completion**
   - Check for success message
   - Open QFieldCloud project in QGIS
   - Should see three new layers:
     - Poles_Planted (green circles)
     - Poles_Surveyed (blue circles)
     - Poles_Unknown (gray circles)

---

## ✅ Verification Checklist

Run these checks to confirm everything works:

### 1. Server Running
```bash
pm2 list
# Should show "poles-sync" with status "online"
```

### 2. Port Listening
```bash
sudo netstat -tulpn | grep 3001
# Should show node process listening on 0.0.0.0:3001
```

### 3. Health Check
```bash
curl http://localhost:3001/health
# Should return JSON with "success": true
```

### 4. Web UI Accessible
```bash
curl http://72.61.166.168:3001
# Should return HTML content
```

### 5. Database Connection
```bash
curl http://localhost:3001/api/home-projects-count
# Should return {"success":true,"count":<number>}
```

### 6. Projects Loaded
```bash
curl http://localhost:3001/api/projects | python3 -m json.tool
# Should return list of projects
```

All checks pass? ✅ **Ready for production use!**

---

## 🔧 Common Issues & Fixes

### Issue: Port 3001 already in use

**Symptoms:**
- PM2 shows "error" or "stopped"
- Error: "EADDRINUSE"

**Fix:**
```bash
# Find process using port 3001
sudo lsof -ti:3001

# Kill the process
sudo kill -9 $(sudo lsof -ti:3001)

# Restart
pm2 restart poles-sync
```

### Issue: npm install fails

**Symptoms:**
- "Cannot find module" errors
- Package installation errors

**Fix:**
```bash
# Clear npm cache
npm cache clean --force

# Remove node_modules
rm -rf node_modules

# Reinstall
npm install
```

### Issue: Python scripts not executable

**Symptoms:**
- "Permission denied" when running scripts
- Sync fails immediately

**Fix:**
```bash
chmod +x scripts/*.py
chmod +x sync-wrapper.sh
```

### Issue: Database connection fails

**Symptoms:**
- "Connection refused"
- "Authentication failed"

**Fix:**
```bash
# Verify credentials in .env
cat .env

# Test connection manually
python3 -c "
import psycopg2
conn = psycopg2.connect(
    host='ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech',
    port=5432,
    database='neondb',
    user='neondb_owner',
    password='npg_ZmS1lhvnx9HW'
)
print('✅ Connection successful')
conn.close()
"
```

### Issue: No Home projects found

**Symptoms:**
- Extraction completes but finds 0 poles
- "No Home projects found" message

**Fix:**
```bash
# Verify Home projects exist in database
python3 scripts/extract_poles.py

# Check extraction output - should list projects
```

---

## 🚀 Enable Auto-Start on Boot

Make sure Poles Sync starts automatically after server reboot:

```bash
# Save current PM2 processes
pm2 save

# Generate startup script
pm2 startup systemd

# Run the command PM2 outputs (it will give you a sudo command)
# Example: sudo env PATH=... pm2 startup systemd ...

# Verify
sudo systemctl status pm2-root
```

**Test reboot:**
```bash
# Reboot server
sudo reboot

# After reboot, check if running
pm2 list
# Should show poles-sync running
```

---

## 📊 Monitoring

### View Logs in Real-Time

```bash
# All logs
pm2 logs poles-sync

# Only errors
pm2 logs poles-sync --err

# Last 100 lines
pm2 logs poles-sync --lines 100
```

### View Log Files

```bash
# Navigate to logs directory
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/logs

# View output log
tail -f output.log

# View error log
tail -f error.log
```

### Check Resource Usage

```bash
# PM2 monitoring dashboard
pm2 monit

# Or just status
pm2 status
```

---

## 🛑 Stop/Disable Service

### Temporary Stop

```bash
# Stop service
pm2 stop poles-sync

# Start again later
pm2 start poles-sync
```

### Permanent Removal

```bash
# Stop and delete from PM2
pm2 delete poles-sync

# Remove from PM2 startup
pm2 unstartup systemd

# Remove directory (CAUTION!)
# cd /home/louisdup/VF/vps/hostinger/qfield
# rm -rf poles-sync-ui
```

---

## 🔄 Update/Restart Procedures

### Quick Restart

```bash
pm2 restart poles-sync
```

### Full Restart (with dependency check)

```bash
pm2 stop poles-sync
npm install
pm2 start poles-sync
```

### Configuration Change

```bash
# Edit .env
nano .env

# Restart to apply
pm2 restart poles-sync
```

---

## 🎯 Production Checklist

Before using in production:

- [ ] Tested sync on sandbox project
- [ ] Verified all three layers appear correctly
- [ ] Checked layer styling (green, blue, gray)
- [ ] Confirmed pole counts match expectations
- [ ] OES Sync (port 3000) still working
- [ ] PM2 auto-start configured
- [ ] Monitoring/alerting set up (optional)
- [ ] Backup procedures documented
- [ ] Team trained on how to use UI

---

## 📱 Using the Web UI

### Step-by-Step

1. **Open Browser**
   ```
   http://72.61.166.168:3001
   ```

2. **Check Status Bar**
   - Home Projects count should show (e.g., 45)
   - Total Poles should show after first sync
   - Last Sync Time updates after each sync

3. **Select Project**
   - Click dropdown: "Destination Project"
   - Choose target project
   - All QFieldCloud projects are listed

4. **Start Sync**
   - Click "Start Poles Sync" button
   - Progress bar appears
   - Logs show real-time progress
   - Wait ~30-60 seconds

5. **Verify Success**
   - Success message appears
   - "Last Sync Time" updates
   - "Total Poles" updates
   - Open project in QFieldCloud/QGIS to see layers

---

## 🔐 Security Notes

- Database credentials in `.env` - keep secure
- Service runs on port 3001 - configure firewall if needed
- No authentication on web UI - add if deploying publicly
- Only accessible from internal network by default

---

## 📞 Support

**Issues?** Contact VelocityFibre team

**Logs Location:**
```
/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/logs/
```

**Data Location:**
```
/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/data/
```

---

## 🎉 Done!

Your Poles Sync Module is now:
- ✅ Deployed
- ✅ Running on port 3001
- ✅ Auto-starting on boot
- ✅ Independent from OES Sync
- ✅ Ready to use

**Next:** Open http://72.61.166.168:3001 and start syncing poles! 🚀
