# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## Overview

This is a **self-hosted QFieldCloud deployment** on Hostinger VPS with custom sync modules for Velocity Fibre field operations. The system includes:

- **QFieldCloud Server**: Docker-based deployment for mobile GIS data collection
- **OES Sync Module**: Web UI for syncing OES (Optical Equipment Schedule) reports with field connections
- **Poles Sync Module**: Web UI for extracting and consolidating pole data from multiple projects
- **Marketing Sync Module**: Web UI for syncing marketing activations from FibreFlow database ⚠️ (Partially working - layer visibility issue)

**Production URLs:**
- QFieldCloud: https://qfield.fibreflow.app (Custom Domain) or https://srv1083126.hstgr.cloud
- OES Sync UI: http://72.61.166.168:3000
- Poles Sync UI: http://72.61.166.168:3000/poles
- Marketing Sync UI: http://72.61.166.168:3000/marketing ⚠️ (Layer visibility issue - see docs/sessions/2025-11-26_Marketing_Sync_Implementation.md)

---

## Architecture

### Deployment Stack

```
VPS: srv1083126.hstgr.cloud (72.61.166.168)
├── QFieldCloud (Docker Compose)
│   ├── nginx (ports 80, 443) - Reverse proxy + SSL + gzip compression (70-90% bandwidth savings)
│   ├── app (Django/Gunicorn) - QFieldCloud API
│   ├── db (PostgreSQL 13 + PostGIS) - Main database (port 5433 external)
│   ├── minio (S3-compatible) - File storage
│   ├── worker_wrapper (2 replicas) - Background jobs
│   └── memcached, smtp4dev, ofelia
│
├── Integrated Sync Server (PM2 - port 3000) - qfield-sync
│   ├── Node.js Express server (integrated-server.js)
│   ├── OES Sync Module (/)
│   │   ├── Python extraction scripts
│   │   └── Data directory: /root/oes_sync/
│   ├── Poles Sync Module (/poles)
│   │   ├── Python extraction/consolidation scripts
│   │   └── Data directory: /root/poles-sync-ui/data/
│   └── Marketing Sync Module (/marketing) ⚠️ INCOMPLETE
│       ├── Python extraction/upload scripts
│       └── Data directory: /root/marketing_sync/data/
│
⚠️ KNOWN ISSUE (Marketing): Layer uploads successfully but appears greyed out in QField app
   See: docs/sessions/2025-11-26_Marketing_Sync_Implementation.md
```

### Databases

**QFieldCloud Production Database:**
- Host: srv1083126.hstgr.cloud
- Port: 5433 (external), 5432 (internal Docker)
- Database: `qfieldcloud_db`
- User: `qfieldcloud_db_admin`
- Password: See `.env.production` or `QUICK_REFERENCE.md`
- Connection: `psql -h srv1083126.hstgr.cloud -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db`

**Neon PostgreSQL (for sync modules):**
- Host: ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech
- Port: 5432
- Database: `neondb`
- User: `neondb_owner`
- Password: `npg_ZmS1lhvnx9HW`
- Used by: Poles extraction scripts to query QFieldCloud project data

**FibreFlow Neon Database (for Marketing sync):**
- Host: ep-dry-night-a9qyh4sj-pooler.gwc.azure.neon.tech
- Port: 5432
- Database: `neondb`
- User: `neondb_owner`
- Password: `npg_aRNLhZc1G2CD`
- Tables: `marketing_activations`, `onemap_properties`

### File Storage
- **QFieldCloud files**: MinIO (S3-compatible) at `http://72.61.166.168:8010`
- **OES sync data**: `/root/oes_sync/data/`
- **Poles sync data**: `/root/poles-sync-ui/data/`
- **Marketing sync data**: `/root/marketing_sync/data/`

---

## Common Commands

### SSH Access
```bash
# SSH to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Or from approved locations (key-based auth)
ssh root@srv1083126.hstgr.cloud
```

### QFieldCloud Operations

**Check services:**
```bash
cd /opt/qfieldcloud
docker compose ps
```

**View logs:**
```bash
docker compose logs -f app
docker compose logs -f nginx
docker compose logs -f db
```

**Restart services:**
```bash
docker compose restart app
docker compose restart nginx
```

**Collect static files (if CSS/JS missing):**
```bash
docker compose exec app python manage.py collectstatic --noinput
docker compose restart nginx
```

**Create user:**
```bash
docker compose exec app python manage.py shell << 'PYEOF'
from qfieldcloud.core.models import Person
user = Person.objects.create(username='name', email='email@example.com')
user.set_password('password')
user.is_staff = True  # Optional: for admin access
user.is_superuser = True  # Optional: for superuser
user.save()
PYEOF
```

**Database access:**
```bash
# Via Docker (from VPS)
docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db

# Direct remote access (from anywhere)
psql -h srv1083126.hstgr.cloud -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db
```

### OES Sync Module

**Process manager:**
```bash
pm2 status qfield-sync
pm2 logs qfield-sync
pm2 restart qfield-sync
```

**Manual sync test:**
```bash
cd /root/oes_sync/scripts
export QFIELD_PROJECT_ID=899ab752-a566-4c16-b3b3-f42973b85a5e
./run_oes_sync.sh
```

**Files:**
- Server: `/root/qfield-sync-ui/`
- Scripts: `/root/oes_sync/scripts/`
- Data: `/root/oes_sync/data/`

### Poles Sync Module

**Process manager:**
```bash
pm2 status poles-sync
pm2 logs poles-sync
pm2 restart poles-sync
```

**Manual sync:**
```bash
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui
./sync-wrapper.sh <project_id>
```

**Individual scripts:**
```bash
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/scripts
python3 extract_poles.py         # Extract from Home projects
python3 consolidate_poles.py     # Merge duplicates (5m tolerance)
python3 upload_poles.py <id>     # Upload to QFieldCloud
```

---

## Key Concepts

### QFieldCloud Data Model

**Critical field: `core_project.project_details` (JSONB)**
- This field controls what displays in the QField mobile app
- Contains: CRS, extent, layers_by_id
- Each layer must have: `is_valid: true` and `error_code: "no_error"`

**Data flow:**
1. User uploads QGIS project (.qgs + .gpkg files)
2. `core_project` record created
3. `filestorage_file` + `filestorage_fileversion` records created
4. `core_job` (type='process_projectfile') runs
5. Background worker validates files and populates `project_details`
6. `core_packagejob` creates download package
7. QField app downloads and displays

**Important tables:**
- `core_project` - Project metadata, layer definitions
- `filestorage_file` - File registry
- `filestorage_fileversion` - File storage locations
- `core_delta` - Field data changes (PostGIS geometry + JSONB)
- `core_job` - Background processing status

### OES Sync Process

1. Upload OES Excel report (from Fibertime)
2. Extract ~101k Home Connections from QFieldCloud projects
3. Match with OES report (~3.5k matches, 93% match rate)
4. Create GeoPackage with matched connections
5. Auto-configure QGIS layer (orange points)
6. Upload to Fibertime_Projects

**Key files:**
- `extract_home_connections_api.py` - Downloads connection data via API
- `match_oes_connections.py` - Matches OES report with connections
- `import_to_qfield.py` - Uploads GeoPackage to QFieldCloud
- `configure_qgis_layer.py` - Auto-configures layer styling

### Poles Sync Process

1. Query Neon database for all "Home" projects
2. Extract ~5,270 poles with varying PolePlant status
3. Consolidate duplicates (5m GPS tolerance)
4. Categorize into three layers:
   - Poles_Planted (PolePlant='Yes') - ~630 poles, green
   - Poles_Surveyed (PolePlant='No') - ~125 poles, blue
   - Poles_Unknown (PolePlant=NULL) - ~4,500 poles, gray
5. Upload to destination project with auto-configured styling

**Key files:**
- `extract_poles.py` - Query database, extract pole data
- `consolidate_poles.py` - Merge duplicates, categorize by status
- `upload_poles.py` - Upload GeoJSON layers to QFieldCloud

---

## Development Workflow

### Making Changes to Sync Modules

**OES Sync:**
```bash
# Edit files in local repo
cd /home/louisdup/VF/vps/hostinger/qfield/scripts/

# Deploy to VPS
rsync -avz -e "ssh -i ~/.ssh/qfield_vps" \
  /home/louisdup/VF/vps/hostinger/qfield/scripts/ \
  root@72.61.166.168:/root/oes_sync/scripts/

# Restart service
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart qfield-sync"
```

**Poles Sync:**
```bash
# Edit files locally
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/

# Deploy entire directory
rsync -avz -e "ssh -i ~/.ssh/qfield_vps" \
  --exclude node_modules --exclude data \
  /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/ \
  root@72.61.166.168:/root/poles-sync-ui/

# Restart
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "pm2 restart poles-sync"
```

### Testing Changes

1. **Test locally first** (if possible with API tokens)
2. **Deploy to VPS**
3. **Monitor logs**: `pm2 logs <service-name>`
4. **Test via web UI**
5. **Verify in QFieldCloud** (check files uploaded, layers configured)
6. **Test in QField mobile app** (sync and verify display)

### Backup Before Changes

```bash
# Backup OES scripts
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /root/oes_sync/scripts && cp import_to_qfield.py import_to_qfield.py.backup-$(date +%Y%m%d-%H%M%S)"

# Backup server.js
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "cd /root/qfield-sync-ui && cp server.js server.js.backup-$(date +%Y%m%d-%H%M%S)"
```

---

## Troubleshooting

> **📋 NEW (2025-11-26): Error Log Available!**
> **ALWAYS check `docs/ERROR_LOG.md` first** when encountering errors - it contains historical issues with complete solutions, diagnostic steps, and quick lookup indexes.
>
> **Error Log Features:**
> - Cross-reference index (by symptom, component, error code)
> - Step-by-step diagnostic procedures
> - Exact commands for fixes
> - Prevention guidelines
> - Error statistics
>
> **Example:** If you see "401 authentication failed" errors, check ERR-001 in the error log for the complete solution.

### QFieldCloud Issues

**Layers not displaying in QField app:**
1. Check layer validity:
   ```sql
   SELECT
       jsonb_object_keys(project_details->'layers_by_id') as layer_id,
       project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as is_valid,
       project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'error_code' as error
   FROM core_project
   WHERE id = '<project-uuid>';
   ```
2. Verify files exist in `filestorage_file` table
3. Check processing jobs: `SELECT * FROM core_job WHERE project_id = '<uuid>' ORDER BY created_at DESC;`
4. Re-upload QGIS project if validation failed

**Static files not loading (admin UI shows no CSS):**
```bash
cd /opt/qfieldcloud
docker compose exec app python manage.py collectstatic --noinput
docker compose restart nginx
```

**Database connection issues:**
- Verify port 5433 is exposed: `docker compose ps`
- Check firewall: `sudo ufw status`
- Test connection from outside VPS

### OES Sync Issues

**Sync fails or times out:**
1. Check PM2 logs: `pm2 logs qfield-sync --err`
2. Test scripts manually: `cd /root/oes_sync/scripts && ./run_oes_sync.sh`
3. Verify API token: `cat /root/qfield-sync-ui/.env`
4. Check disk space: `df -h`

**Matched connections file empty:**
- Verify OES Excel format (must have Drop Number column)
- Check extraction output: `cat /root/oes_sync/data/home_connections/home_connections_all.csv | wc -l`
- Review matching script: `cd /root/oes_sync/scripts && python3 match_oes_connections.py`

**Layer not appearing in QField:**
1. Check file uploaded: QFieldCloud web UI → Files
2. Re-run layer config: `python3 configure_qgis_layer.py <project-id>`
3. Force sync in QField app
4. Manual fallback: Add layer in QGIS Desktop

### Poles Sync Issues

**No poles extracted:**
1. Test database connection:
   ```bash
   python3 -c "import psycopg2; conn = psycopg2.connect(host='ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech', port=5432, database='neondb', user='neondb_owner', password='npg_ZmS1lhvnx9HW'); print('✅ Connected'); conn.close()"
   ```
2. Verify Home projects exist in database
3. Check extraction output: `cat /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/data/poles_raw_latest.json | python3 -m json.tool`

**Upload fails:**
- Verify project ID is valid
- Check consolidated files exist: `ls -lh /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/data/poles_*_latest.geojson`
- Review upload logs

---

## Security Notes

### Credentials
- SSH keys stored in: `~/.ssh/qfield_vps` (local), `/root/.ssh/authorized_keys` (VPS)
- API tokens: `.env` files (NOT in git)
- Database passwords: See `config/.env.production` or `QUICK_REFERENCE.md`

### Exposed Services
- Port 80, 443: QFieldCloud (HTTPS with Let's Encrypt)
- Port 3000: OES Sync UI (HTTP, no auth - **development only**)
- Port 3001: Poles Sync UI (HTTP, no auth - **development only**)
- Port 5433: PostgreSQL (external access)

### Production Hardening (Recommended)
1. Add basic authentication to sync UIs
2. Configure nginx reverse proxy for sync UIs with HTTPS
3. Implement rate limiting
4. Restrict by IP whitelist
5. Move API tokens to environment variables only

---

## Important Files Reference

### Documentation
- `README.md` - Main QFieldCloud deployment info
- `docs/README.md` - **Complete documentation index with quick links**
- **`docs/ERROR_LOG.md`** - **Historical errors with fixes (CHECK THIS FIRST when troubleshooting!)**
- `docs/TROUBLESHOOTING.md` - Common issues and solutions
- `docs/database/QUICK_REFERENCE.md` - Database queries and connection commands
- `docs/database/QFIELDCLOUD_DATABASE_SCHEMA.md` - Complete database schema reference
- `docs/database/USEFUL_DB_QUERIES.sql` - 40+ ready-to-use SQL queries
- `docs/database/DATABASE_SCHEMA_VISUAL.txt` - ASCII diagram of table relationships
- `docs/deployment/DEPLOYMENT_SUMMARY.md` - Sync modules overview
- `docs/oes-sync/OES_SYNC_MODULE_README.md` - Complete OES sync documentation
- `docs/poles-sync/POLES_MODULE_SPECIFICATION.md` - Poles sync requirements
- `docs/sessions/` - Session summaries and work logs

### Configuration
- `config/.env.production` - QFieldCloud environment variables
- `/root/qfield-sync-ui/.env` - OES Sync API tokens
- `/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/.env` - Poles Sync config
- `docker/docker-compose.override.prod.yml` - Production Docker overrides

### Scripts
- `scripts/extract_home_connections_api.py` - OES: Extract connections
- `scripts/match_oes_connections.py` - OES: Match with report
- `scripts/import_to_qfield.py` - OES: Upload to QFieldCloud
- `poles-sync-ui/scripts/extract_poles.py` - Poles: Extract from database
- `poles-sync-ui/scripts/consolidate_poles.py` - Poles: Merge duplicates
- `poles-sync-ui/scripts/upload_poles.py` - Poles: Upload to QFieldCloud

---

## API Tokens

**QFieldCloud API Token (for sync modules):**
- Location: `/root/qfield-sync-ui/.env` (QFIELD_API_TOKEN)
- Usage: Authenticate API requests to QFieldCloud
- Generate: QFieldCloud web UI → Settings → API Tokens

**Never commit API tokens to git** - They are in `.gitignore`

---

## Users

**QFieldCloud Users:**
- admin / velo2025 (superuser)
- Hein / velo2025 (superuser)
- Jaun / velo2025 (superuser)

**VPS Access:**
- root user via SSH key authentication only

---

## Backups

**QFieldCloud Database:**
- Automated daily backups to Backblaze B2 at 2 AM UTC
- Script: `/opt/qfieldcloud/backup.sh`
- Bucket: `qfieldcloud-backups-velocityfibre`
- Verify: `rclone ls backblaze:qfieldcloud-backups-velocityfibre`

**Configuration Files:**
- Backed up locally in `/home/louisdup/VF/vps/hostinger/qfield/config/`
- Script backups created before changes with timestamp

---

## Testing

### Test QFieldCloud API
```bash
# Status endpoint
curl -k https://qfield.fibreflow.app/api/v1/status/

# Authentication
curl -k -X POST https://qfield.fibreflow.app/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"velo2025"}'
```

### Test Sync Modules
```bash
# OES Sync health
curl http://72.61.166.168:3000/health

# Poles Sync health
curl http://72.61.166.168:3001/health

# Get statistics
curl http://72.61.166.168:3001/api/stats
```

---

## Performance Optimizations

**🚀 Nginx Optimizations (Implemented: 2025-11-26)**

### gzip Compression ✅ ACTIVE
- **Status:** Enabled and working
- **Savings:** 70-90% bandwidth reduction
- **Config:** `/opt/qfieldcloud/conf/nginx/config.d/compression.conf`
- **Test:** `curl -s -H "Accept-Encoding: gzip" -I https://qfield.fibreflow.app/api/v1/status/ | grep Content-Encoding`
- **Results:**
  - Small API responses: 17% reduction
  - HTML pages: 72% reduction
  - Large JSON/GeoJSON: 80-90% reduction (estimated)
  - Monthly savings: ~10.5 GB bandwidth

### Proxy Caching ✅ ACTIVE (Proof of Concept)
- **Status:** Working on `/api/v1/status/` endpoint
- **Performance:** 22% faster (1.03s → 0.80s TTFB)
- **Cache Duration:** 1 minute
- **Test:** `curl -s -I https://qfield.fibreflow.app/api/v1/status/ | grep X-Cache-Status`
- **Expansion:** Can add more endpoints (projects, users, files)
- **Potential:** 25-50x faster for larger cached responses

### Rate Limiting ⚠️ BLOCKED
- **Status:** Requires http context access (not available via config.d)
- **Solution:** Needs custom Docker image rebuild
- **Deferred:** Until infrastructure rebuild

**See:** `docs/NGINX_IMPLEMENTATION_LOG.md` for complete details

---

## Known Limitations

1. **QFieldCloud**: Running with `DEBUG=1` for static file serving (see `TROUBLESHOOTING.md`)
2. **OES Sync**: No authentication (development environment)
3. **Poles Sync**: 5m GPS tolerance for duplicate merging (configurable)
4. **Single server**: No high availability (all services on one VPS)

---

## Support Resources

- **QField Docs**: https://docs.qfield.org
- **QFieldCloud Docs**: https://docs.qfield.org/cloud/
- **PostGIS Docs**: https://postgis.net/documentation/
- **Local Documentation**: All markdown files in this repository
