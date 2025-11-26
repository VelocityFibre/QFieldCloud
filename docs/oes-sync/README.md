# OES Sync Module

**Purpose:** Synchronize OES (Optical Equipment Schedule) reports from Fibertime with QFieldCloud field data.

**Status:** ✅ Production  
**URL:** http://72.61.166.168:3000  
**Location:** `/root/qfield-sync-ui/` on VPS

---

## What It Does

1. **Upload** OES Excel report from Fibertime
2. **Extract** ~101k Home Connections from QFieldCloud projects  
3. **Match** OES report with connections (~3.5k matches, 93% rate)
4. **Convert** to GeoPackage with auto-configured styling (orange points)
5. **Upload** to Fibertime_Projects in QFieldCloud
6. **Result** Field teams see updated connection status in QField mobile app

---

## Key Features

- Web UI with drag & drop upload
- Real-time log streaming
- Project selector dropdown
- Automatic layer configuration
- PM2 process management

---

## Quick Access

**Web Interface:** http://72.61.166.168:3000

**Documentation:**
- [Complete Module Guide](OES_SYNC_MODULE_README.md)
- [Quick Start](QUICK_START_OES_SYNC.md)
- [Auto Layer Config](OES_AUTO_LAYER_CONFIG.md)
- [Version History](OES_SYNC_VERSION_HISTORY.md)

---

## Architecture

```
Browser (port 3000)
    ↓
Express.js Server (/root/qfield-sync-ui/)
    ↓
Bash Orchestrator (run_oes_sync.sh)
    ↓
Python Scripts (/root/oes_sync/scripts/)
    ├── extract_home_connections_api.py
    ├── match_oes_connections.py
    └── import_to_qfield.py
    ↓
QFieldCloud API (qfield.fibreflow.app)
```

---

## Management

**Check status:**
```bash
ssh root@72.61.166.168
pm2 status qfield-sync
pm2 logs qfield-sync
```

**Restart:**
```bash
pm2 restart qfield-sync
```

**Manual test:**
```bash
cd /root/oes_sync/scripts
./run_oes_sync.sh
```

---

**Module maintained by:** Velocity Fibre  
**Built with:** Claude Code
