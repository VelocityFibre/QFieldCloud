# QFieldCloud VPS Deployment

**Status:** ✅ Operational (QFieldCloud), ⚠️ VPS Connection Issue (SSH timeout)
**Deployed:** October 24, 2025
**Custom Domain:** ✅ Configured
**Server:** srv1083126.hstgr.cloud (72.61.166.168)

---

## 🚀 Quick Access

### QFieldCloud
- **Custom Domain:** https://qfield.fibreflow.app
- **Direct Server:** https://srv1083126.hstgr.cloud
- **Admin Panel:** https://qfield.fibreflow.app/admin/

### Sync Modules
- **OES Sync UI:** http://72.61.166.168:3000 (⚠️ Check status)
- **Poles Sync UI:** http://72.61.166.168:3001

### SSH Access
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```
⚠️ **Note:** Currently experiencing connection timeouts (as of 2025-11-26)

---

## 📚 Documentation

### Quick Start
- **OES Sync Module:** [docs/oes-sync/README.md](docs/oes-sync/README.md)
- **Poles Sync Module:** [docs/poles-sync/README.md](docs/poles-sync/README.md)
- **Database Reference:** [docs/database/DATABASE_DOCUMENTATION_INDEX.md](docs/database/DATABASE_DOCUMENTATION_INDEX.md)
- **Deployment Guide:** [docs/deployment/DEPLOYMENT_SUMMARY.md](docs/deployment/DEPLOYMENT_SUMMARY.md)

### For Claude Code
- **AI Assistant Guide:** [CLAUDE.md](CLAUDE.md)

### Complete Documentation Index
```
docs/
├── oes-sync/          # OES Sync Module (7 documents)
├── poles-sync/        # Poles Sync Module (8 documents)
├── database/          # Database schema and queries (5 documents)
├── deployment/        # Deployment procedures (4 documents)
└── archive/           # Historical documentation (7 documents)
```

---

## 🎯 What This Repository Contains

### 1. QFieldCloud Server
Self-hosted mobile GIS data collection platform
- Docker Compose stack (nginx, Django, PostgreSQL, MinIO)
- Production database: PostgreSQL 13 + PostGIS
- File storage: S3-compatible MinIO
- Automated backups to Backblaze B2

### 2. OES Sync Module
Web UI for syncing OES reports with field data
- **Purpose:** Match OES reports (~3.5k connections) with field data (~101k connections)
- **URL:** http://72.61.166.168:3000
- **Tech:** Express.js + Python automation scripts
- **Docs:** [docs/oes-sync/MODULE_OVERVIEW.md](docs/oes-sync/MODULE_OVERVIEW.md)

### 3. Poles Sync Module
Web UI for extracting and consolidating pole data
- **Purpose:** Extract ~5,270 poles from Home projects, consolidate by status
- **URL:** http://72.61.166.168:3001
- **Tech:** Express.js + Python extraction scripts
- **Docs:** [poles-sync-ui/README.md](poles-sync-ui/README.md)

---

## 🔧 Quick Commands

### QFieldCloud Operations
```bash
# Check services
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose ps

# View logs
docker compose logs -f app

# Restart
docker compose restart app
```

### OES Sync Management
```bash
# Check status
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
pm2 status qfield-sync

# View logs
pm2 logs qfield-sync

# Restart
pm2 restart qfield-sync
```

### Poles Sync Management
```bash
# Check status
pm2 status poles-sync

# View logs
pm2 logs poles-sync

# Restart
pm2 restart poles-sync
```

### Database Access
```bash
# Remote connection
psql -h srv1083126.hstgr.cloud -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db

# Via Docker (from VPS)
docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db
```

---

## 🔐 Security & Credentials

### Users
- **admin** / velo2025 (superuser)
- **Hein** / velo2025 (superuser)
- **Jaun** / velo2025 (superuser)

### SSH Access
- Key: `~/.ssh/qfield_vps`
- User: `root`
- Host: `72.61.166.168` or `srv1083126.hstgr.cloud`

### API Tokens
- Location: `/root/qfield-sync-ui/.env` on VPS
- **Never commit to git** - Protected by `.gitignore`

### Database Passwords
- See: `config/.env.production` or `docs/database/QUICK_REFERENCE.md`

---

## ⚠️ Current Status Alert

### VPS Connection Issue (2025-11-26)
**Symptom:** SSH connection timing out after 2 minutes

**Immediate Actions:**
1. Test if VPS is reachable:
   ```bash
   ping 72.61.166.168
   curl http://72.61.166.168:3000/health
   curl https://qfield.fibreflow.app/api/v1/status/
   ```

2. If web services work but SSH doesn't:
   - Use Hostinger control panel web terminal
   - Or contact Hostinger support

3. If web services also down:
   - VPS may need restart
   - Check Hostinger control panel

**Recovery:**
- See [docs/deployment/DEPLOYMENT_SUMMARY.md](docs/deployment/DEPLOYMENT_SUMMARY.md)
- Or [docs/oes-sync/MODULE_OVERVIEW.md](docs/oes-sync/MODULE_OVERVIEW.md) section 4

---

## 🏗️ System Architecture

```
VPS: srv1083126.hstgr.cloud (72.61.166.168)
│
├── QFieldCloud (Docker) - Ports 80, 443, 5433
│   ├── nginx - Reverse proxy + SSL
│   ├── app - Django/Gunicorn API
│   ├── db - PostgreSQL 13 + PostGIS
│   ├── minio - S3-compatible storage
│   └── workers - Background jobs
│
├── OES Sync (PM2) - Port 3000
│   ├── /root/qfield-sync-ui/ - Express.js server
│   └── /root/oes_sync/ - Python scripts + data
│
└── Poles Sync (PM2) - Port 3001
    └── /root/poles-sync-ui/ - Express.js + Python scripts
```

---

## 📊 Key Metrics

### QFieldCloud
- **Projects:** Multiple Velocity Fibre field projects
- **Database:** PostgreSQL 13.5 + PostGIS 3.1.4
- **Tables:** 52 application tables
- **Backups:** Daily at 2 AM UTC to Backblaze B2

### OES Sync
- **Extraction:** ~101,102 Home Connections
- **Matching:** ~3,503 matches (93% rate)
- **Processing Time:** 2-3 minutes

### Poles Sync
- **Total Poles:** ~5,270
- **Planted:** ~630 (green layer)
- **Surveyed:** ~125 (blue layer)
- **Unknown:** ~4,500 (gray layer)

---

## 🔍 Troubleshooting

### Quick Diagnostic
```bash
# Test all services
curl https://qfield.fibreflow.app/api/v1/status/
curl http://72.61.166.168:3000/health
curl http://72.61.166.168:3001/health

# Check processes (from VPS)
pm2 status
docker compose ps
```

### Common Issues
- **Layers not showing:** [docs/database/QUICK_REFERENCE.md](docs/database/QUICK_REFERENCE.md)
- **OES sync fails:** [docs/oes-sync/OES_SYNC_MODULE_README.md](docs/oes-sync/OES_SYNC_MODULE_README.md) → Troubleshooting
- **Static files missing:** [docs/deployment/TROUBLESHOOTING.md](docs/deployment/TROUBLESHOOTING.md)

---

## 📞 Support

**Official Resources:**
- QField Docs: https://docs.qfield.org
- QFieldCloud Docs: https://docs.qfield.org/cloud/
- PostGIS Docs: https://postgis.net/documentation/

**Local Documentation:**
- See `docs/` directory for comprehensive guides
- Database queries: `USEFUL_DB_QUERIES.sql`
- For AI assistance: `CLAUDE.md`

---

**Maintained by:** Velocity Fibre Team
**Infrastructure:** Hostinger VPS
**Documentation:** Claude Code (claude.ai/code)
**Last Updated:** 2025-11-26
