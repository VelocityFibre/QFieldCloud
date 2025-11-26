# QField OES Sync Module - Complete Documentation

**Version:** 4.1
**Status:** ✅ Production
**Last Updated:** 2025-11-25
**Location:** `/root/qfield-sync-ui/` on VPS (72.61.166.168)

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Security Configuration](#security-configuration)
4. [Installation & Deployment](#installation--deployment)
5. [User Guide](#user-guide)
6. [API Reference](#api-reference)
7. [Troubleshooting](#troubleshooting)
8. [Maintenance](#maintenance)

---

## 🎯 Overview

### Purpose
Automates the synchronization of OES (Optical Equipment Status) reports from Fibertime with QFieldCloud projects. Allows field teams to see up-to-date connection status on mobile devices.

### Workflow
```
1. Upload OES Report (.xlsx/.xls/.csv)
   ↓
2. Extract Home Connections from QFieldCloud project (~100k connections)
   ↓
3. Match OES report data with extracted connections (~3,500 matches)
   ↓
4. Convert to GeoPackage format (.gpkg)
   ↓
5. Upload updated data back to QFieldCloud
   ↓
6. Field teams see updated status in QField mobile app
```

### Key Features
- ✅ Web-based UI with drag & drop file upload
- ✅ Project selector (13 active projects)
- ✅ Real-time log streaming via Server-Sent Events
- ✅ Live statistics (extracted, matched, errors, warnings)
- ✅ Automatic GeoPackage conversion
- ✅ Direct QFieldCloud API integration
- ✅ PM2 process management with auto-restart

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     User's Browser                           │
│              http://72.61.166.168:3000                       │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP/SSE
                     ↓
┌─────────────────────────────────────────────────────────────┐
│              Express.js Web Server (Port 3000)               │
│  • /api/health      - Health check                           │
│  • /api/projects    - List/create QField projects            │
│  • /api/upload      - Upload OES report                      │
│  • /api/sync        - Run sync process (SSE streaming)       │
└────────────────────┬────────────────────────────────────────┘
                     │
         ┌───────────┴────────────┐
         │                        │
         ↓                        ↓
┌────────────────────┐   ┌────────────────────────┐
│   File Storage     │   │   Bash Script Runner   │
│ /root/oes_sync/    │   │  run_oes_sync.sh       │
│  data/oes_reports/ │   └────────┬───────────────┘
└────────────────────┘            │
                                  ↓
                    ┌─────────────────────────────┐
                    │   Python Automation         │
                    │  1. extract_*.py            │
                    │  2. match_*.py              │
                    │  3. import_to_qfield.py     │
                    └──────────┬──────────────────┘
                               │ HTTPS API calls
                               ↓
                    ┌─────────────────────────────┐
                    │   QFieldCloud API           │
                    │  qfield.fibreflow.app/api   │
                    └─────────────────────────────┘
```

### Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Web Server** | Express.js | ^4.18.2 |
| **File Upload** | Multer | ^1.4.5-lts.1 |
| **Process Manager** | PM2 | Latest |
| **Backend Scripts** | Python 3 | 3.x |
| **GIS Processing** | GeoPandas, Fiona | Latest |
| **Frontend** | Vanilla JS + HTML5 | - |
| **API Protocol** | REST + Server-Sent Events | - |

### File Structure

```
/root/qfield-sync-ui/          ← Web application
├── server.js                  ← Express.js server (338 lines)
├── package.json               ← Node.js dependencies
├── package-lock.json
├── node_modules/              ← Installed packages
└── public/
    └── index.html             ← Frontend UI (gradient purple design)

/root/oes_sync/                ← Automation scripts
├── scripts/
│   ├── run_oes_sync.sh        ← Main orchestration script
│   ├── extract_home_connections_api.py
│   ├── match_oes_connections.py
│   └── import_to_qfield.py
└── data/
    ├── oes_reports/           ← Uploaded Excel files
    │   └── oes_report_latest.xlsx
    ├── home_connections/      ← Extracted GeoJSON
    │   └── home_connections_*.json
    └── matched_connections/   ← Matched GeoPackage
        └── matched_connections_*.gpkg
```

---

## 🔐 Security Configuration

### ⚠️ Current Security Issues

| Issue | Severity | Current State | Recommended Fix |
|-------|----------|---------------|-----------------|
| **Hardcoded API Token** | 🔴 CRITICAL | Token in source code | Use environment variables |
| **No Authentication** | 🔴 CRITICAL | Public access on port 3000 | Add basic auth or IP whitelist |
| **No HTTPS** | 🟡 MEDIUM | HTTP only | Add nginx reverse proxy with SSL |
| **Token Inconsistency** | 🟡 MEDIUM | Different tokens in server.js and Python | Centralize in .env file |
| **Open Port** | 🟡 MEDIUM | Port 3000 publicly accessible | Configure firewall rules |
| **No Rate Limiting** | 🟡 MEDIUM | Unlimited requests | Add express-rate-limit |
| **No Input Sanitization** | 🟠 LOW | File extension check only | Add file content validation |

### 🛡️ Security Improvements Needed

#### 1. Environment Variables Configuration

**Create `/root/qfield-sync-ui/.env`:**
```bash
# QFieldCloud API Configuration
QFIELD_API_URL=https://qfield.fibreflow.app/api/v1
QFIELD_API_TOKEN=YmFcDD4fNHu5P0j2i2xCn5AVt7JjmSnJOVHntObwCHHlE35nAE0C9LuNF9N0coTk5gNLcUsvYRUb0GH0ZJT2bGcyej5Y3apeVsPS

# Server Configuration
PORT=3000
NODE_ENV=production

# Security
BASIC_AUTH_USER=admin
BASIC_AUTH_PASS=<strong-password-here>

# Paths
OES_REPORTS_DIR=/root/oes_sync/data/oes_reports
SYNC_SCRIPT=/root/oes_sync/scripts/run_oes_sync.sh
```

**Update server.js to use env vars:**
```javascript
require('dotenv').config();

const QFIELD_API_TOKEN = process.env.QFIELD_API_TOKEN;
const OES_REPORTS_DIR = process.env.OES_REPORTS_DIR || '/root/oes_sync/data/oes_reports';
```

#### 2. Add Basic Authentication

**Install express-basic-auth:**
```bash
npm install express-basic-auth dotenv
```

**Add to server.js:**
```javascript
const basicAuth = require('express-basic-auth');

// Add before routes
app.use(basicAuth({
  users: {
    [process.env.BASIC_AUTH_USER]: process.env.BASIC_AUTH_PASS
  },
  challenge: true,
  realm: 'QField OES Sync'
}));
```

#### 3. Add HTTPS via Nginx Reverse Proxy

**Create `/etc/nginx/sites-available/qfield-oes-sync`:**
```nginx
server {
    listen 80;
    server_name sync.qfield.fibreflow.app;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name sync.qfield.fibreflow.app;

    ssl_certificate /etc/letsencrypt/live/sync.qfield.fibreflow.app/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/sync.qfield.fibreflow.app/privkey.pem;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;

        # SSE support
        proxy_set_header Connection '';
        proxy_buffering off;
        proxy_cache off;
        chunked_transfer_encoding off;

        # Headers
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Enable and get SSL certificate:**
```bash
ln -s /etc/nginx/sites-available/qfield-oes-sync /etc/nginx/sites-enabled/
certbot --nginx -d sync.qfield.fibreflow.app
systemctl reload nginx
```

#### 4. Firewall Configuration

**Lock down port 3000 (only allow localhost):**
```bash
# Remove public access to port 3000
ufw delete allow 3000/tcp

# Only nginx proxy can access it (localhost)
# Port 3000 only listens on 127.0.0.1
```

**Update server.js to bind to localhost only:**
```javascript
app.listen(PORT, '127.0.0.1', () => {
  console.log(`🚀 QField OES Sync Server v4`);
  console.log(`Listening on: http://127.0.0.1:${PORT}`);
  console.log(`Public access via: https://sync.qfield.fibreflow.app`);
});
```

#### 5. Rate Limiting

**Install and configure:**
```bash
npm install express-rate-limit
```

```javascript
const rateLimit = require('express-rate-limit');

const syncLimiter = rateLimit({
  windowMs: 5 * 60 * 1000, // 5 minutes
  max: 5, // Max 5 sync operations per 5 minutes
  message: 'Too many sync requests, please try again later'
});

app.post('/api/sync', syncLimiter, (req, res) => {
  // ... sync logic
});
```

---

## 📦 Installation & Deployment

### Prerequisites

**On VPS:**
- Node.js 14+ installed
- PM2 process manager
- Python 3.x with required packages:
  - `pandas`, `geopandas`, `requests`, `fiona`
- QFieldCloud running and accessible
- SSH access to VPS

### Initial Deployment

**1. Upload application files:**
```bash
# From local machine
cd /tmp/qfield-sync-ui
rsync -avz -e "ssh -i ~/.ssh/qfield_vps" ./ root@72.61.166.168:/root/qfield-sync-ui/
```

**2. SSH to VPS and install:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /root/qfield-sync-ui

# Install Node.js dependencies
npm install

# Create .env file (see Security Configuration section)
nano .env

# Set permissions
chmod 600 .env
chmod 755 public/
```

**3. Start with PM2:**
```bash
pm2 start server.js --name qfield-sync
pm2 save
pm2 startup  # Enable auto-start on boot
```

**4. Verify running:**
```bash
pm2 status
curl http://localhost:3000/api/health
# Should return: {"status":"ok"}
```

### Update Deployment

**To deploy updates:**
```bash
# Local: Upload changes
rsync -avz -e "ssh -i ~/.ssh/qfield_vps" /tmp/qfield-sync-ui/ root@72.61.166.168:/root/qfield-sync-ui/

# VPS: Restart
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /root/qfield-sync-ui && npm install && pm2 restart qfield-sync"
```

---

## 👤 User Guide

### Accessing the UI

**Current (Direct IP):**
```
http://72.61.166.168:3000
```

**Recommended (After nginx setup):**
```
https://sync.qfield.fibreflow.app
```

### Step-by-Step Usage

#### 1. Upload OES Report

1. Open browser to sync UI
2. Drag & drop Excel file onto purple dropzone (or click to browse)
3. Supported formats: `.xlsx`, `.xls`, `.csv`
4. Max file size: 50 MB
5. Click **"Upload to VPS"**
6. Wait for confirmation: ✅ *File uploaded successfully*

#### 2. Select Project

1. Click **"Refresh Projects"** to load latest project list
2. Select target project from dropdown (e.g., "Fibertime_Projects")
3. **OR** Create new project:
   - Click **"Create New Project"**
   - Enter project name
   - Add description (optional)
   - Click **"Create"**

#### 3. Run Sync

1. Click **"🚀 Run OES Sync Now"**
2. Watch live logs stream in right panel:
   ```
   ▶ Starting sync: Fibertime_Projects (Jaun)
   ⏳ This will take 2-3 minutes...

   Step 1/3: Extracting Home Connections...
   ✅ Extracted 101,102 connections

   Step 2/3: Matching with OES report...
   ✅ Matched 3,492 connections

   Step 3/3: Uploading to QFieldCloud...
   ✅ Upload successful (0.50 MB)

   ✅ Sync complete!
   ```
3. Check statistics panel (left side):
   - 📊 Extracted: 101,102
   - 📊 Matched: 3,492
   - ⚠️ Warnings: 0
   - ❌ Errors: 0

#### 4. Verify in QFieldCloud

1. Open https://qfield.fibreflow.app
2. Navigate to selected project
3. Check for new layer: `matched_connections_YYYYMMDD_HHMMSS.gpkg`
4. Download to QField mobile app
5. Field teams can now see updated connection statuses

---

## 🔌 API Reference

### Endpoints

#### `GET /api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

---

#### `GET /api/projects`
List all QFieldCloud projects accessible to authenticated user.

**Response:**
```json
[
  {
    "id": "baf29cb3-2483-4924-b7c0-47953ac2851e",
    "name": "Fibertime_Projects",
    "description": "Main project",
    "owner": "admin",
    "is_public": false,
    "created_at": "2025-10-15T10:30:00Z"
  },
  ...
]
```

**Error Response:**
```json
{
  "error": "API error: 401"
}
```

---

#### `POST /api/projects`
Create new QFieldCloud project.

**Request Body:**
```json
{
  "name": "New Project Name",
  "description": "Optional description"
}
```

**Response:**
```json
{
  "id": "new-uuid-here",
  "name": "New Project Name",
  "description": "Optional description",
  "owner": "admin",
  "is_public": false
}
```

---

#### `POST /api/upload`
Upload OES report file.

**Request:**
- Content-Type: `multipart/form-data`
- Field name: `file`
- Accepted extensions: `.xlsx`, `.xls`, `.csv`
- Max size: 50 MB

**Response:**
```json
{
  "success": true,
  "filename": "oes_report_latest.xlsx",
  "size": 404567
}
```

**Error Response:**
```json
{
  "error": "No file"
}
```

---

#### `POST /api/sync`
Run OES sync process with real-time log streaming.

**Request Body:**
```json
{
  "projectId": "baf29cb3-2483-4924-b7c0-47953ac2851e"
}
```

**Response:** Server-Sent Events (text/event-stream)

**Event Types:**

1. **Start Event:**
```
data: {"type":"start","projectId":"...","timestamp":"2025-11-25T08:00:00Z"}
```

2. **Log Event:**
```
data: {"type":"log","message":"Step 1/3: Extracting...","timestamp":"2025-11-25T08:00:05Z"}
```

3. **Error Event:**
```
data: {"type":"error","message":"Failed to connect","timestamp":"2025-11-25T08:00:10Z"}
```

4. **Complete Event:**
```
data: {"type":"complete","success":true,"exitCode":0,"stats":{"extracted":101102,"matched":3492,"errors":0,"warnings":0},"projectId":"...","timestamp":"2025-11-25T08:02:45Z"}
```

5. **Keepalive:**
```
:keepalive 15s
```

---

## 🐛 Troubleshooting

### Common Issues

#### Issue: "Error loading projects"

**Cause:** API token expired or invalid

**Fix:**
```bash
# Check token expiry
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
docker exec qfieldcloud-app-1 python manage.py shell -c "
from django.contrib.auth.models import User
from qfieldcloud.authentication.models import AuthToken
user = User.objects.get(username='admin')
token = AuthToken.objects.filter(user=user).first()
print(f'Expires: {token.expires_at}')
"

# Generate new 10-year token if needed (see Security Configuration)
```

---

#### Issue: "Sync failed" but no logs

**Cause:** Python stdout buffering

**Fix:** Already implemented in v4.1
- Environment variable `PYTHONUNBUFFERED=1` forces immediate output
- If still occurring, check bash script for stray redirects

---

#### Issue: Upload fails with "No file"

**Cause:** Permissions on upload directory

**Fix:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
chmod 755 /root/oes_sync/data/oes_reports/
ls -la /root/oes_sync/data/oes_reports/
```

---

#### Issue: Port 3000 not accessible

**Cause:** Firewall blocking

**Fix:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
ufw status
ufw allow 3000/tcp
```

---

#### Issue: Server not starting after reboot

**Cause:** PM2 startup not configured

**Fix:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 startup
pm2 save
```

---

## 🔧 Maintenance

### Viewing Logs

**PM2 logs:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 logs qfield-sync --lines 100
```

**Follow live:**
```bash
pm2 logs qfield-sync -f
```

### Restarting Service

```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 restart qfield-sync
```

### Checking Process Status

```bash
pm2 status
pm2 info qfield-sync
```

### Disk Space Monitoring

**Check upload directory size:**
```bash
du -sh /root/oes_sync/data/oes_reports/
du -sh /root/oes_sync/data/matched_connections/
```

**Clean old reports (keep last 10):**
```bash
cd /root/oes_sync/data/matched_connections/
ls -t matched_connections_*.gpkg | tail -n +11 | xargs rm -f
```

### Performance Metrics

**Monitor resource usage:**
```bash
pm2 monit
```

**Check memory:**
```bash
pm2 info qfield-sync | grep memory
```

---

## 📊 Statistics & Metrics

### Typical Sync Performance

| Metric | Value |
|--------|-------|
| **Upload time** | 1-2 seconds (400 KB file) |
| **Extraction time** | 30-45 seconds (101k connections) |
| **Matching time** | 60-90 seconds (3.5k matches) |
| **Upload to QFieldCloud** | 5-10 seconds (0.5 MB gpkg) |
| **Total sync time** | 2-3 minutes |

### Success Criteria

✅ **Successful Sync:**
- Exit code: 0
- Extracted: > 100,000 connections
- Matched: > 3,000 connections
- Errors: 0
- Warnings: < 10
- GeoPackage size: 0.4-0.6 MB

⚠️ **Warning Conditions:**
- Matched < 2,000 (incomplete OES report)
- Warnings > 20 (data quality issues)
- Sync time > 5 minutes (performance degradation)

❌ **Failure Conditions:**
- Exit code: non-zero
- Extracted: 0 (API failure)
- Errors: > 0 (critical failure)
- No GeoPackage created

---

## 🚀 Future Enhancements

### Planned Features

1. **Email Notifications**
   - Send summary email after each sync
   - Alert on errors/warnings

2. **Scheduling**
   - Daily automatic sync at specified time
   - Cron job integration

3. **History/Audit Trail**
   - Database of sync runs
   - Downloadable reports

4. **Multi-User Support**
   - User accounts with different permissions
   - Activity logs

5. **Advanced Statistics**
   - Charts and graphs
   - Trend analysis over time

6. **Webhook Integration**
   - Notify external systems on sync completion
   - Slack/Teams notifications

---

## 📞 Support & Contact

**For Issues:**
1. Check this documentation
2. Review PM2 logs: `pm2 logs qfield-sync`
3. Test manually: `/root/oes_sync/scripts/run_oes_sync.sh`
4. Check QFieldCloud status: https://qfield.fibreflow.app

**Maintained By:** Velocity Fibre Team
**Documentation By:** Claude (Anthropic AI)
**Last Review:** 2025-11-25

---

## 📄 License & Attribution

**QFieldCloud:** AGPL-3.0 (https://github.com/opengisch/qfieldcloud)
**Express.js:** MIT License
**This Module:** Proprietary - Velocity Fibre

---

**End of Documentation**
