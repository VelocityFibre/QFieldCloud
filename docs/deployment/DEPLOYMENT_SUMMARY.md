# QFieldCloud Sync Modules - Deployment Summary

**Date:** 2025-11-25
**VPS:** srv1083126.hstgr.cloud (72.61.166.168)
**Status:** ✅ Production

---

## 📦 Deployed Modules

### 1. OES Sync Module (v5.0)

**Status:** ✅ Fully Operational

**Access:** http://72.61.166.168:3000

**What it does:**
- Uploads OES Excel reports from Fibertime
- Extracts 101k+ Home Connections from QFieldCloud
- Matches with OES report (~3.5k matches)
- Creates GeoPackage with matched connections
- **Auto-configures QGIS layer (orange points)**
- Updates Fibertime_Projects automatically

**Process Manager:** PM2 (auto-restart on boot)

**Files:**
```
/root/qfield-sync-ui/
├── server.js                    # Express.js web server
├── .env                          # API token (secured)
└── public/index.html            # Web UI

/root/oes_sync/scripts/
├── run_oes_sync.sh              # Main orchestration
├── extract_home_connections_api.py
├── match_oes_connections.py
├── import_to_qfield.py          # Upload + auto-config
└── configure_qgis_layer.py      # NEW: Auto-layer config
```

**Recent Updates (2025-11-25):**
- ✅ Fixed client disconnect bug (req → res)
- ✅ Added auto-layer configuration
- ✅ Minimal security hardening (tokens in .env)
- ✅ Layer appears automatically in QField app

**Documentation:**
- `/home/louisdup/VF/vps/hostinger/qfield/OES_SYNC_MODULE_README.md`
- `/home/louisdup/VF/vps/hostinger/qfield/OES_AUTO_LAYER_CONFIG.md`

---

### 2. Poles Sync Module

**Status:** 🟡 Planned - Not Built Yet

**Purpose:** Extract surveyed poles from Pole Audit projects

**Data Source:**
- MAM_Pole_Audit (1,971 poles)
- LAW_Pole_Audit (~1,500 poles)
- ETW_Pole_Audit (~800 poles)
- MOA_Pole_Audit (~1,000 poles)

**Total:** ~5,270 poles

**Key Fields:**
- `label_1` - Pole ID (e.g., MAM.P.A659)
- `PolePlant` - Status (Yes/No/NULL)
- Coordinates (lat/lon)

**Design:** Completely separate from OES sync
- Different UI tab or separate port
- Independent sync process
- Won't affect OES functionality

**Documentation:**
- `/home/louisdup/VF/vps/hostinger/qfield/POLES_DATA_ANALYSIS.md`
- `/home/louisdup/VF/vps/hostinger/qfield/POLES_MODULE_SPECIFICATION.md`
- `/home/louisdup/VF/vps/hostinger/qfield/POLES_MODULE_PLAN.md`

**Next Steps:** Awaiting confirmation from Jaun, then build

---

## 🔐 Security Status

### Current State (Dev Environment)

✅ **Implemented:**
- API tokens in `.env` file (not hardcoded)
- `.gitignore` protects secrets

⏳ **Recommended for Production:**
- Basic authentication (credentials required)
- HTTPS via nginx reverse proxy
- Rate limiting
- IP whitelist

**Guide:** See `OES_SYNC_MODULE_README.md` Section: Security Configuration

---

## 🚀 Quick Commands

### OES Sync Management

**View status:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 status qfield-sync
```

**View logs:**
```bash
pm2 logs qfield-sync --lines 50
```

**Restart:**
```bash
pm2 restart qfield-sync
```

**Update code:**
```bash
# From local
rsync -avz -e "ssh -i ~/.ssh/qfield_vps" /tmp/qfield-sync-ui/ root@72.61.166.168:/root/qfield-sync-ui/

# On VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 restart qfield-sync
```

### Manual OES Sync Test

```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /root/oes_sync/scripts
export QFIELD_PROJECT_ID=899ab752-a566-4c16-b3b3-f42973b85a5e
./run_oes_sync.sh
```

### Manual Layer Configuration

```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /root/oes_sync/scripts
python3 configure_qgis_layer.py 899ab752-a566-4c16-b3b3-f42973b85a5e
```

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 User's Browser                           │
│           http://72.61.166.168:3000                      │
└────────────────┬────────────────────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────────────────────┐
│          OES Sync Web Server (PM2)                       │
│                Port 3000                                 │
│  • Upload OES Excel                                      │
│  • Select Project                                        │
│  • Trigger Sync                                          │
│  • Live Log Streaming (SSE)                              │
└────────────────┬────────────────────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────────────────────┐
│          Automation Scripts (Python/Bash)                │
│  1. extract_home_connections_api.py                      │
│  2. match_oes_connections.py                             │
│  3. import_to_qfield.py                                  │
│  4. configure_qgis_layer.py ← NEW                        │
└────────────────┬────────────────────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────────────────────┐
│          QFieldCloud API                                 │
│     https://qfield.fibreflow.app/api/v1                  │
│  • Download Home Connections                             │
│  • Upload Matched GeoPackage                             │
│  • Download/Upload QGIS Project File                     │
└─────────────────────────────────────────────────────────┘
```

---

## 🗂️ Project Structure

```
/home/louisdup/VF/vps/hostinger/qfield/
├── README.md                           # Main QFieldCloud docs
├── DEPLOYMENT_SUMMARY.md               # This file
│
├── OES_SYNC_MODULE_README.md           # Complete OES docs
├── OES_AUTO_LAYER_CONFIG.md            # Auto-layer feature
├── QFIELD_SYNC_UI_DEPLOYED.md          # Original deployment
│
├── POLES_DATA_ANALYSIS.md              # Poles research
├── POLES_MODULE_SPECIFICATION.md       # Poles requirements
├── POLES_MODULE_PLAN.md                # Implementation plan
│
└── scripts/
    └── harden-oes-sync.sh              # Security hardening

VPS: /root/qfield-sync-ui/
├── server.js                           # Web server
├── .env                                 # Environment vars
├── package.json
└── public/index.html                   # Frontend UI

VPS: /root/oes_sync/
├── scripts/
│   ├── run_oes_sync.sh                 # Main orchestrator
│   ├── extract_home_connections_api.py
│   ├── match_oes_connections.py
│   ├── import_to_qfield.py
│   └── configure_qgis_layer.py         # NEW
└── data/
    ├── oes_reports/                    # Uploaded Excel
    ├── home_connections/               # Extracted data
    ├── matched_connections/            # Matched CSV
    └── gpkg/                           # Final GeoPackage
```

---

## 🎯 Success Metrics

### OES Sync Performance (Typical Run)

| Metric | Value |
|--------|-------|
| Upload OES file | 1-2 sec (400 KB) |
| Extract connections | 45 sec (101k) |
| Match with OES | 90 sec (3.5k) |
| Create GeoPackage | 5 sec (0.5 MB) |
| Upload to QField | 5 sec |
| **Configure layer** | **3 sec** ← NEW |
| **Total time** | **2-3 min** |

### Data Volumes

| Dataset | Count |
|---------|-------|
| Total Home Connections | 101,102 |
| OES Report Connections | 3,759 |
| Matched Connections | 3,503 |
| Match Rate | 93% |

---

## 🐛 Known Issues & Workarounds

### Issue: Layer not showing after sync

**Root Cause:** Project file not refreshed in QField app

**Workaround:**
1. Open QField app
2. Long-press on Fibertime_Projects
3. Select "Synchronize"
4. Wait for download
5. Refresh map

---

### Issue: "Network error" during sync

**Root Cause:** Browser timeout (> 2-3 min wait)

**Status:** FIXED (2025-11-25)
- Changed disconnect detection from `req` to `res`
- Added keepalive messages every 15 sec

---

## 📞 Support & Troubleshooting

**If OES sync fails:**
1. Check PM2 logs: `pm2 logs qfield-sync`
2. Test manually: `cd /root/oes_sync/scripts && ./run_oes_sync.sh`
3. Check API token: `cat /root/qfield-sync-ui/.env`

**If layer doesn't appear:**
1. Verify file uploaded: Check QFieldCloud web UI
2. Re-run config: `python3 configure_qgis_layer.py <project-id>`
3. Manual fallback: Add layer in QGIS Desktop

**For new features/bugs:**
- Contact: Claude AI (via conversation)
- Documentation: `/home/louisdup/VF/vps/hostinger/qfield/`

---

## 🔄 Backup & Recovery

### Configuration Backups

**Server code:**
```bash
/root/qfield-sync-ui/server.js.backup-*
/root/oes_sync/scripts/import_to_qfield.py.backup-*
```

### Recovery Procedures

**Restore OES sync:**
```bash
ssh root@72.61.166.168
cd /root/qfield-sync-ui
cp server.js.backup-YYYYMMDD-HHMMSS server.js
pm2 restart qfield-sync
```

**Rebuild from scratch:**
See `OES_SYNC_MODULE_README.md` → Installation & Deployment

---

## 📅 Changelog

### 2025-11-25 (v5.0)
- ✅ Fixed critical client disconnect bug
- ✅ Added automatic QGIS layer configuration
- ✅ Minimal security hardening (env vars)
- ✅ Comprehensive documentation
- ✅ Poles module research & planning

### 2025-11-24 (v4.0)
- ✅ Project dropdown selector
- ✅ Live log streaming (SSE)
- ✅ PM2 deployment
- ✅ Real-time statistics

### Earlier (v1-3)
- ✅ Initial OES sync automation
- ✅ Standalone Express.js UI
- ✅ Python extraction/matching scripts

---

**Maintained by:** Velocity Fibre Team
**Documentation by:** Claude (Anthropic AI)
**Last Updated:** 2025-11-25

