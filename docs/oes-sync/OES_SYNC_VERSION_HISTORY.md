# QField OES Sync - Version History & Changelog

**Purpose:** Clear documentation to prevent version confusion and ensure everyone knows which version is deployed where.

---

## 🚀 Current Production Status

| Environment | Version | URL | Status | Last Updated |
|------------|---------|-----|--------|--------------|
| **Production App** | **v5.0** | `https://app.fibreflow.app/admin/qfield-sync` | ✅ LIVE | 2025-11-25 |
| **Dev Standalone** | v4.0 | `http://72.61.166.168:3000` | ⚠️ OLD | 2025-11-25 |
| **Poles Sync** | v1.0 | `https://app.fibreflow.app/admin/poles-sync` | ✅ LIVE | 2025-11-25 |

---

## 📋 Version Comparison Matrix

| Feature | v1-v3 | v4 (Standalone) | **v5 (Production)** |
|---------|-------|----------------|---------------------|
| **Project Selection** | ❌ No (hardcoded "test") | ✅ Yes | ✅ **Yes** |
| **Create New Project** | ❌ No | ✅ Yes | ✅ **Yes** |
| **Real-time Logs** | ❌ No | ✅ Yes | ✅ **Yes** |
| **SSE Streaming** | ❌ No | ✅ Yes | ✅ **Yes** |
| **Auto-layer Config** | ❌ No | ✅ Yes | ✅ **Yes** |
| **File Upload** | ✅ Yes | ✅ Yes | ✅ **Yes** |
| **Platform** | Next.js Pages | Standalone HTML/Express | **Next.js Pages** |
| **Project ID** | Hardcoded | Dynamic (dropdown) | **Dynamic (dropdown)** |
| **Deployment** | Production VPS | Dev VPS (port 3000) | **Production VPS** |

---

## 📖 Detailed Version History

### **v5.0 - Production with Project Selection** ✅ CURRENT
**Date:** 2025-11-25
**Status:** ✅ Deployed to Production
**Location:** `https://app.fibreflow.app/admin/qfield-sync`

#### What's New:
- ✅ **Project Selection Dropdown** - Choose any QFieldCloud project
- ✅ **Create New Project Button** - Create projects on-the-fly
- ✅ **Dynamic Project ID** - No more hardcoded "test" project
- ✅ **Refresh Projects** - Reload project list anytime
- ✅ **Enhanced API** - `/api/qfield/projects` supports GET + POST
- ✅ **Updated Sync API** - `/api/qfield/oes-sync` accepts `projectId`

#### Files Changed:
```
/pages/admin/qfield-sync.tsx       - v5 with project selection UI
/pages/api/qfield/projects.ts      - Added POST (create project)
/pages/api/qfield/oes-sync.ts      - Added projectId parameter
```

#### Why This Version Exists:
**THIS IS THE VERSION THAT WAS MISSING!** We built v4 standalone but never deployed it to production Next.js app. v5 is v4's features integrated into the production Next.js application.

#### Deployment Steps Taken:
1. Converted v4 HTML/vanilla JS to React/TypeScript
2. Updated API endpoints to support projectId
3. Copied files to production VPS
4. Rebuilt Next.js (`npm run build`)
5. Restarted PM2 (`pm2 restart fibreflow-prod`)

---

### **v4.0 - Standalone UI with Project Selection** ⚠️ NOT DEPLOYED TO PRODUCTION
**Date:** 2025-11-25 (Morning)
**Status:** ⚠️ Dev only (port 3000)
**Location:** `/tmp/qfield-sync-ui-v4/` (local dev files)

#### Features:
- ✅ Project dropdown
- ✅ Create new project
- ✅ Real-time streaming logs
- ✅ Standalone Express.js app
- ❌ **Never deployed to production Next.js app**

#### Why The Confusion:
v4 was built as a standalone HTML/JavaScript app running on Express.js on dev VPS port 3000. It was **NOT** integrated into the production Next.js application at `app.fibreflow.app`.

---

### **v3.0 - Streaming Logs Fix** ✅ SUPERSEDED
**Date:** 2025-11-24
**Status:** ✅ Fixed streaming, ❌ No project selection

#### What Changed:
- ✅ Fixed server-side streaming (SSE)
- ✅ Added line buffering
- ✅ Keepalive heartbeat (15s)
- ✅ Better error handling
- ❌ Still hardcoded to "test" project

#### Quote from Documentation:
> "🔧 What Was Fixed:
> 1. Server-Side Streaming ✅
> 2. UI Improvements ✅
> 3. Monitoring ✅
> **DID NOT** add project selection - it was always hardcoded"

---

### **v2.0 - Security Hardening** ✅ SUPERSEDED
**Date:** 2025-11-25 (Early)
**Status:** Backend prepared for project selection, frontend never updated

#### What Changed:
- ✅ Backend `/api/sync` accepts `projectId` parameter
- ✅ Environment variables for sensitive data
- ✅ Basic authentication
- ✅ Rate limiting
- ❌ Frontend UI never updated to send projectId

#### Code Evidence:
```javascript
// From harden-oes-sync.sh line 358:
const projectId = req.body.projectId || 'baf29cb3-2483-4924-b7c0-47953ac2851e';
```

Backend was ready, but frontend was never built!

---

### **v1.0 - Initial Release** ✅ SUPERSEDED
**Date:** 2025-11-20
**Status:** Basic functionality only

#### Features:
- ✅ Upload OES report
- ✅ Run sync script
- ❌ Hardcoded to "test" project
- ❌ No streaming logs
- ❌ No project selection

---

## 🗂️ File Locations Reference

### Production (app.fibreflow.app)
```
VPS: root@72.60.17.245:/var/www/fibreflow/

Frontend:
/pages/admin/qfield-sync.tsx          ← v5 with project selection
/pages/admin/poles-sync.tsx           ← Poles sync (separate feature)

API:
/pages/api/qfield/oes-sync.ts         ← Accepts projectId
/pages/api/qfield/projects.ts         ← GET + POST (create projects)
/pages/api/qfield/oes-upload.ts       ← File upload
/pages/api/qfield/poles-sync.ts       ← Poles API (separate)

Built:
/.next/server/pages/admin/qfield-sync.html  ← v5 built output
```

### Dev Server (Standalone)
```
VPS: root@72.61.166.168:3000
Location: /root/qfield-sync-ui/

Files:
/root/qfield-sync-ui/public/index.html   ← v4 standalone UI
/root/qfield-sync-ui/server.js           ← Express server
```

### VPS Scripts
```
VPS: root@72.61.166.168 or root@72.60.17.245
Location: /root/oes_sync/

Scripts:
/root/oes_sync/scripts/run_oes_sync.sh              ← Main sync script
/root/oes_sync/scripts/extract_home_connections_api.py
/root/oes_sync/scripts/match_oes_connections.py
/root/oes_sync/scripts/import_to_qfield.py
/root/oes_sync/scripts/configure_qgis_layer.py      ← Auto-layer config

Data:
/root/oes_sync/data/oes_reports/        ← Uploaded files
/root/oes_sync/data/home_connections/   ← Extracted data
/root/oes_sync/data/matched_connections/ ← Matched results
```

---

## 🔍 How to Verify Current Version

### Check Production Version:
```bash
# SSH to production
ssh root@72.60.17.245

# Check version in source
grep "Version:" /var/www/fibreflow/pages/admin/qfield-sync.tsx

# Should show:
# Version: 5.0
# Date: 2025-11-25
# Features: Project selection, create new projects, auto-layer config, real-time logs
```

### Check Built Output:
```bash
# Check build date
ls -lah /var/www/fibreflow/.next/server/pages/admin/qfield-sync.html

# Should be recent (Nov 25 2025)
```

### Test in Browser:
1. Open: `https://app.fibreflow.app/admin/qfield-sync`
2. You should see:
   - ✅ "QField OES Sync v5" in header
   - ✅ "🎯 QFieldCloud Project" section
   - ✅ Dropdown with "Select a project..."
   - ✅ "🔄 Refresh" button
   - ✅ "➕ New Project" button

If you **don't** see these, v5 is NOT deployed!

---

## 🚨 Common Confusion Points

### 1. "Why does the dev server look different?"
**Answer:** The dev standalone server (`http://72.61.166.168:3000`) runs v4 HTML/Express app. Production (`https://app.fibreflow.app`) runs v5 Next.js app. They're **different apps**!

### 2. "I thought we had project selection?"
**Answer:** We did! In v4 standalone. But it was never deployed to production until v5.

### 3. "The backend supports projectId but UI doesn't show it?"
**Answer:** That was v2-v3. The backend was ready but frontend wasn't updated. Fixed in v5.

### 4. "Where did the project selection go?"
**Answer:** Check which version is deployed. If you see v1-v3, there's no project selection. Deploy v5.

---

## 📝 Deployment Checklist (To Avoid Confusion)

When deploying a new version, follow these steps:

### 1. **Update Source Files**
```bash
# Edit these files in FF_React repo:
/pages/admin/qfield-sync.tsx
/pages/api/qfield/oes-sync.ts
/pages/api/qfield/projects.ts
```

### 2. **Copy to Production**
```bash
scp pages/admin/qfield-sync.tsx root@72.60.17.245:/var/www/fibreflow/pages/admin/
scp pages/api/qfield/oes-sync.ts root@72.60.17.245:/var/www/fibreflow/pages/api/qfield/
scp pages/api/qfield/projects.ts root@72.60.17.245:/var/www/fibreflow/pages/api/qfield/
```

### 3. **Rebuild Next.js**
```bash
ssh root@72.60.17.245 "cd /var/www/fibreflow && npm run build"
```

### 4. **Restart PM2**
```bash
ssh root@72.60.17.245 "pm2 restart fibreflow-prod"
```

### 5. **Verify**
```bash
# Check version
ssh root@72.60.17.245 "grep 'Version:' /var/www/fibreflow/pages/admin/qfield-sync.tsx"

# Check built file date
ssh root@72.60.17.245 "ls -lah /var/www/fibreflow/.next/server/pages/admin/qfield-sync.html"
```

### 6. **Test in Browser**
- Open: `https://app.fibreflow.app/admin/qfield-sync`
- Verify project selection UI is visible
- Test creating a new project
- Test running sync

### 7. **Update This Document**
```bash
# Update "Current Production Status" table
# Update "Last Updated" date
# Add new version section if major changes
```

---

## 🎯 Quick Reference

### To Check What's Deployed:
```bash
ssh root@72.60.17.245 "grep -A 2 'Version:' /var/www/fibreflow/pages/admin/qfield-sync.tsx"
```

### To Deploy New Version:
```bash
# 1. Copy files
scp [source] root@72.60.17.245:/var/www/fibreflow/[destination]

# 2. Rebuild
ssh root@72.60.17.245 "cd /var/www/fibreflow && npm run build"

# 3. Restart
ssh root@72.60.17.245 "pm2 restart fibreflow-prod"
```

### To Access:
- **Production:** `https://app.fibreflow.app/admin/qfield-sync`
- **Dev Standalone:** `http://72.61.166.168:3000`
- **Poles Sync:** `https://app.fibreflow.app/admin/poles-sync`

---

## 📞 Support

**Having version confusion?**

1. Check this document's "Current Production Status" table
2. Verify version in browser at `https://app.fibreflow.app/admin/qfield-sync`
3. Check source code version on VPS
4. If mismatch, rebuild and restart

**Questions?**
- Check: `/home/louisdup/VF/vps/hostinger/qfield/OES_SYNC_VERSION_HISTORY.md`
- Compare: Production files vs local FF_React files

---

## 🎉 Summary

**v5 = Production with Project Selection (CURRENT)**
- Where: `https://app.fibreflow.app/admin/qfield-sync`
- What: Full Next.js app with project dropdown & create
- When: 2025-11-25

**No more confusion!** This document is the source of truth. Update it with every deployment.

---

**Last Updated:** 2025-11-25
**Maintained By:** Claude + Louis
**Version:** 1.0 of this documentation
