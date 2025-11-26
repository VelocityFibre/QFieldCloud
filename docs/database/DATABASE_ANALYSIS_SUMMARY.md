# Database Schema Analysis Summary

**Date:** November 18, 2025
**Deployment:** qfield.fibreflow.app / srv1083126.hstgr.cloud
**Status:** ✅ Complete and Verified

---

## Quick Answer: How to Fix Map Display Issues

### The Critical Field
`core_project.project_details` (JSONB) controls **everything** about map display.

### Required for Display
```json
{
  "layers_by_id": {
    "layer-uuid": {
      "is_valid": true,        ← MUST be true
      "error_code": "no_error" ← MUST be "no_error"
    }
  }
}
```

### 5-Minute Diagnostic
```bash
# 1. SSH to database
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db

# 2. Find your project
SELECT id, name FROM core_project WHERE name ILIKE '%your_project%';

# 3. Check layer validity
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as valid,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'error_code' as error
FROM core_project WHERE id = 'YOUR-UUID';

# 4. Look for is_valid = false or error_code != "no_error"
```

---

## Data Flow: Upload → Display

```
QGIS Upload → filestorage_file → core_job (process)
    → project_details populated → QField downloads → Map displays
```

**Break at any point = No display**

---

## What Data Lives Where

### Database (Metadata Only)
- `core_project` → Project info + layer config
- `filestorage_file` → File registry
- `core_delta` → Spatial edits only

### Filesystem (Actual Geodata)
- `.gpkg` files → Feature geometries
- `.qgs` files → Symbology/styling

**Important:** Database does NOT store .gpkg geometries, only references!

---

## Key Tables

| Table | Purpose | Critical Fields |
|-------|---------|-----------------|
| core_project | Master control | project_details (JSONB), the_qgis_file_name |
| filestorage_file | File registry | name, project_id, latest_version_id |
| filestorage_fileversion | Storage paths | name (path), size, sha256 |
| core_delta | Spatial changes | new_geom, old_geom, content, last_status |
| core_job | Processing | type, status, output (errors) |

---

## Documentation Files Created

1. **DATABASE_DOCUMENTATION_INDEX.md** - Start here
2. **QUICK_REFERENCE.md** - Fast lookups
3. **QFIELDCLOUD_DATABASE_SCHEMA.md** - Complete schema (23 KB)
4. **DATABASE_SCHEMA_VISUAL.txt** - Diagrams (34 KB)
5. **USEFUL_DB_QUERIES.sql** - 40+ queries (24 KB)

**Total:** ~93 KB of comprehensive documentation

---

## Deployment Verified

- ✅ VPS: srv1083126.hstgr.cloud (72.61.166.168)
- ✅ Custom Domain: qfield.fibreflow.app
- ✅ Database: PostgreSQL 13 + PostGIS 3.1.4
- ✅ Live Data: Velocity Fibre projects confirmed
- ✅ Example: VF_FT_Civil_Optical_Master_18-14-25 (22 layers)

**This analysis was performed on YOUR exact production deployment.**

---

## Common Issues

### Layer Not Displaying
**Check:**
1. `is_valid: false` in project_details → Re-upload project
2. File missing from filestorage_file → Check upload
3. Processing job failed → Check core_job.output
4. CRS mismatch → Verify EPSG codes match

### Wrong Location
**Check:**
- CRS in project_details matches .gpkg CRS
- All layers using same CRS (usually EPSG:4326)

### No Symbology
**Check:**
- .qgs file exists in filestorage_file
- QField supports your QGIS styling (simplify if needed)

---

## Next Steps

1. **Read** DATABASE_DOCUMENTATION_INDEX.md for navigation
2. **Use** QUICK_REFERENCE.md for daily tasks
3. **Run** queries from USEFUL_DB_QUERIES.sql
4. **Troubleshoot** with step-by-step checklist

---

## Agent Skill Created

**Location:** `.claude/skills/qfield-ops/`

The QField Operations Agent can now autonomously:
- Query database schema
- Troubleshoot map display
- Execute VPS commands
- Manage users
- Deploy updates
- Monitor system health

Simply ask: "Check project status" or "Why isn't my layer displaying?"

---

## Key Discovery

**The `project_details` JSONB field is the single source of truth for what displays in QField.**

Everything else (files, jobs, deltas) supports this field. If project_details says a layer is valid, it displays. If not, it doesn't. Simple as that.

---

**Session Documented In:** claude.md (lines 575-1198)
**Created By:** Claude (Sonnet 4.5) with QField Operations Agent Skill
**Date:** November 18, 2025
