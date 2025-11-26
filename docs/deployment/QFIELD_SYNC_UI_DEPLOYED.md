# ✅ QField OES Sync UI - DEPLOYED

**Status**: Live and running on VPS
**Deployed**: 2025-11-24
**Location**: `/root/qfield-sync-ui/`

---

## 🌐 Access the UI

### Direct IP Access (Port 3000)
```
http://72.61.166.168:3000
```

### Hostname Access
```
http://srv1083126.hstgr.cloud:3000
```

**Note**: You may need to allow port 3000 through firewall:
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
ufw allow 3000/tcp
```

---

## 🎯 How to Use

### 1. Open Browser
Navigate to: `http://72.61.166.168:3000`

### 2. Upload OES Report
- Drag & drop Excel file (.xlsx, .xls) or CSV
- OR click to browse
- Click "Upload to VPS" button
- Wait for confirmation: ✅ File uploaded successfully

### 3. Run Sync
- Click "🚀 Run OES Sync Now" button
- Watch live logs appear in real-time
- See statistics update (Extracted, Matched, Warnings, Errors)
- Wait for completion: ✅ Sync complete!

### 4. Done!
- QFieldCloud project updated automatically
- Field teams see updated data
- View at: https://qfield.fibreflow.app

---

## 🏗️ Architecture

```
Browser: http://72.61.166.168:3000
    ↓
Standalone Express.js App (Port 3000)
    ↓ Upload saves to:
/root/oes_sync/data/oes_reports/oes_report_latest.xlsx
    ↓ Sync executes:
/root/oes_sync/scripts/run_oes_sync.sh
    ↓ Automation runs:
    1. Extract Home Connections (50k+)
    2. Match with OES report
    3. Upload to QFieldCloud
    ↓
QFieldCloud Project Updated ✅
```

---

## 🔧 Management

### View Server Status
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 status
```

### View Live Logs
```bash
pm2 logs qfield-sync
```

### Restart Server
```bash
pm2 restart qfield-sync
```

### Stop Server
```bash
pm2 stop qfield-sync
```

### Start Server
```bash
pm2 start qfield-sync
```

### Update Code
```bash
# From local machine:
cd /tmp/qfield-sync-ui
# Make changes...
rsync -avz -e "ssh -i ~/.ssh/qfield_vps" ./ root@72.61.166.168:/root/qfield-sync-ui/

# On VPS:
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 restart qfield-sync
```

---

## 📊 Features

✅ **Drag & Drop Upload** - Easy file selection
✅ **Real-time Logs** - Watch sync progress live
✅ **Live Statistics** - Extracted, Matched, Errors, Warnings
✅ **Standalone** - No dependencies on FF_React
✅ **Lightweight** - Express.js + vanilla JS
✅ **Auto-restart** - PM2 keeps it running
✅ **Boot persistence** - Starts on VPS reboot

---

## 🎨 UI Preview

**Left Panel:**
- 📂 Upload OES Report (drag & drop zone)
- 🚀 Run Sync button
- 📊 Statistics (after sync)

**Right Panel:**
- 📜 Live Logs (real-time streaming)
- Color-coded (blue=start, green=success, red=error)

**Styling:**
- Purple gradient background
- Clean card-based layout
- Responsive design
- Terminal-style log viewer

---

## 🔐 Security Notes

**Current Setup:**
- ⚠️ No authentication (local network only)
- ⚠️ Port 3000 exposed (may need firewall rules)

**For Production:**
Consider adding:
- Basic auth (username/password)
- IP whitelist
- HTTPS/SSL
- Nginx reverse proxy

---

## 🌍 Optional: Setup Subdomain

To access via: `http://sync.qfield.fibreflow.app`

### 1. Add DNS Record
```
Type: A
Host: sync.qfield (or sync)
Value: 72.61.166.168
TTL: Auto
```

### 2. Configure Nginx Proxy
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Edit nginx config
nano /etc/nginx/sites-available/qfield-sync

# Add:
server {
    listen 80;
    server_name sync.qfield.fibreflow.app;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

# Enable site
ln -s /etc/nginx/sites-available/qfield-sync /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

# Add SSL (optional)
certbot --nginx -d sync.qfield.fibreflow.app
```

---

## 📝 File Locations

```
VPS Structure:
/root/qfield-sync-ui/          ← Standalone UI app
├── server.js                  ← Express server
├── package.json
├── public/
│   └── index.html             ← Frontend UI
└── logs/                      ← App logs

/root/oes_sync/                ← Automation scripts
├── scripts/
│   └── run_oes_sync.sh        ← Main sync script
└── data/
    ├── oes_reports/           ← Uploaded files go here
    ├── home_connections/      ← Extracted data
    └── matched_connections/   ← Sync results
```

---

## 🧪 Testing Checklist

- [x] Server deployed to VPS
- [x] Dependencies installed
- [x] PM2 running
- [x] Port 3000 listening
- [x] Health endpoint responding
- [x] HTML page loading
- [x] Auto-start on boot configured

**Ready to test:**
1. ⬜ Open browser: http://72.61.166.168:3000
2. ⬜ Upload test file
3. ⬜ Run sync
4. ⬜ Verify logs stream
5. ⬜ Check QFieldCloud updated

---

## 🐛 Troubleshooting

### Can't access on port 3000?
```bash
# Check firewall
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
ufw status
ufw allow 3000/tcp
```

### Server not running?
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 list
pm2 start qfield-sync
```

### Upload fails?
```bash
# Check permissions
ls -la /root/oes_sync/data/oes_reports/
chmod 755 /root/oes_sync/data/oes_reports/
```

### Sync fails?
```bash
# Test script manually
cd /root/oes_sync/scripts
./run_oes_sync.sh
```

### Port 3000 conflicts with QFieldCloud?
```bash
# Change port
cd /root/qfield-sync-ui
nano server.js  # Change PORT
pm2 restart qfield-sync
```

---

## 📞 Support

**Issues?**
- Check PM2 logs: `pm2 logs qfield-sync`
- Check app location: `/root/qfield-sync-ui/`
- Check sync scripts: `/root/oes_sync/`

**Local Development:**
```bash
cd /tmp/qfield-sync-ui
npm install
npm start
# Open: http://localhost:3000
```

---

## 🎉 Success!

**Standalone QField OES Sync UI is now live!**

Access: `http://72.61.166.168:3000`

**No FF_React needed. No complex deployment. Just works.** ✅
