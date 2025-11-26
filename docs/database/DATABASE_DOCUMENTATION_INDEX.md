# QFieldCloud Database Documentation Index

Complete database schema documentation for the QFieldCloud deployment on Hostinger VPS.

Generated: 2025-11-18

---

## Documentation Files

### 1. **QUICK_REFERENCE.md** (8.3 KB) - START HERE!
Quick reference guide for common tasks and troubleshooting.

**Contains:**
- Database connection commands
- 5-minute diagnostic workflow
- Common issues and fixes
- Key tables summary
- Essential PostgreSQL commands

**Use this when:** You need a quick answer or reminder.

---

### 2. **QFIELDCLOUD_DATABASE_SCHEMA.md** (23 KB) - COMPLETE GUIDE
Comprehensive database schema documentation with detailed explanations.

**Contains:**
- Complete table descriptions with all columns
- Data flow diagrams (text-based)
- Detailed explanation of `project_details` JSONB structure
- Layer configuration format
- Delta (data change) structure
- How map display works in QField
- Troubleshooting guide for map display issues
- Example diagnostic queries

**Use this when:** You need to understand how the system works in detail.

---

### 3. **DATABASE_SCHEMA_VISUAL.txt** (34 KB) - VISUAL DIAGRAMS
ASCII art visual representation of the database schema and data flows.

**Contains:**
- Entity relationship diagrams
- Data flow diagrams (Project creation → Map display)
- Data synchronization flow (Field edit → Cloud → Apply)
- Visual troubleshooting guides
- Table relationship diagrams with foreign keys

**Use this when:** You want to visualize the database structure and relationships.

---

### 4. **USEFUL_DB_QUERIES.sql** (24 KB) - READY-TO-USE QUERIES
Collection of copy-paste SQL queries for every common task.

**Contains:**
- 11 sections with 40+ queries:
  1. Project discovery
  2. Layer inspection
  3. File storage verification
  4. Delta (data changes) analysis
  5. Job processing status
  6. User and collaboration
  7. Map display diagnostics
  8. Spatial queries (PostGIS)
  9. Maintenance and cleanup
  10. Administrative queries
  11. Update queries (with cautions)

**Use this when:** You need to run a specific query and want a tested template.

---

## Quick Start

### First Time Setup

1. **Connect to the database:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168
   docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db
   ```

2. **List your projects:**
   ```sql
   SELECT id, name FROM core_project ORDER BY created_at DESC LIMIT 10;
   ```

3. **Pick a project and check its health:**
   ```sql
   -- Replace with your project UUID
   SELECT
       jsonb_object_keys(project_details->'layers_by_id') as layer_id,
       project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer,
       project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as valid
   FROM core_project
   WHERE id = 'your-project-uuid-here';
   ```

---

## Common Tasks

### Find Out Why Layers Don't Display

**Workflow:**

1. Open `QUICK_REFERENCE.md` → "5-Minute Diagnostic" section
2. Run the 4 queries to identify the issue
3. If you need more detail, check `QFIELDCLOUD_DATABASE_SCHEMA.md` → "What Controls Map Display" section
4. For ready queries, see `USEFUL_DB_QUERIES.sql` → Section 7 (Diagnostic Queries)

**Most Common Causes:**
- Layer `is_valid = false` in `project_details`
- File missing in `filestorage_file`
- Incorrect `filename` reference in layer definition
- Wrong CRS or extent

---

### Understand Project Data Structure

**Workflow:**

1. Read `QFIELDCLOUD_DATABASE_SCHEMA.md` → "Database Architecture" section
2. View `DATABASE_SCHEMA_VISUAL.txt` → "PROJECT CREATION FLOW" diagram
3. See example queries in `USEFUL_DB_QUERIES.sql` → Section 1 & 2

---

### Check Data Synchronization

**Workflow:**

1. View `DATABASE_SCHEMA_VISUAL.txt` → "DATA FLOW: FIELD EDIT → CLOUD SYNC" diagram
2. Read `QFIELDCLOUD_DATABASE_SCHEMA.md` → "core_delta" table description
3. Run queries from `USEFUL_DB_QUERIES.sql` → Section 4 (Delta Inspection)

---

### Fix Map Display Issues

**Workflow:**

1. Check `QUICK_REFERENCE.md` → "Common Issues & Fixes"
2. Read `QFIELDCLOUD_DATABASE_SCHEMA.md` → "How to Fix Map Display Issues"
3. View `DATABASE_SCHEMA_VISUAL.txt` → "KEY FIELDS FOR MAP DISPLAY ISSUES"
4. Use queries from `USEFUL_DB_QUERIES.sql` → Section 7 (Diagnostics)

---

## Key Concepts

### The Most Important Field: `core_project.project_details`

This JSONB field contains ALL layer metadata that QField uses to render the map:

- **CRS** - Map projection
- **Extent** - Initial view bounds
- **layers_by_id** - Complete layer definitions including:
  - `is_valid` - **MUST be `true`**
  - `error_code` - **MUST be `"no_error"`**
  - `filename` - **MUST match** `filestorage_file.name`
  - `crs` - Layer coordinate system
  - `wkb_type` - Geometry type

**If this is wrong, the map won't display correctly.**

### Data is Stored in Two Places

1. **Metadata in Database:**
   - Project configuration (`core_project.project_details`)
   - File references (`filestorage_file`, `filestorage_fileversion`)
   - Incremental changes (`core_delta` with PostGIS geometry)
   - User access control (`core_projectcollaborator`)

2. **Actual Files on Disk:**
   - `.qgs` files (QGIS project with symbology)
   - `.gpkg` files (GeoPackage with actual features and geometry)
   - Referenced by `filestorage_fileversion.content` field

### Data Flow: Upload → Display

```
User uploads .qgs + .gpkg
    ↓
core_job processes files
    ↓
project_details populated with layer metadata
    ↓
filestorage_file/fileversion store file references
    ↓
core_packagejob creates download package
    ↓
QField app reads project_details and downloads files
    ↓
Map displays using layer config + file geometry + .qgs symbology
```

---

## Database Schema Overview

### Core Tables (8 most important)

1. **core_project** - Project metadata and layer definitions
2. **filestorage_file** - File registry
3. **filestorage_fileversion** - File storage paths and checksums
4. **core_delta** - Spatial data changes with PostGIS geometry
5. **core_job** - Background processing jobs
6. **core_user** - User accounts
7. **core_projectcollaborator** - Access control
8. **core_packagejob** - Project packaging jobs

### Total Tables: 86
- 48 application tables (`core_*`, `filestorage_*`, `auth_*`, etc.)
- 38 PostGIS/tiger tables (spatial extensions)

### Database: `qfieldcloud_db`
- PostgreSQL 13
- PostGIS 3.1.4
- Port: 5433 (internal to Docker)

---

## Troubleshooting Workflow

### When Layers Don't Display

```
1. Check if layer is valid
   ↓ (if invalid)
2. Check error_code and error_message in project_details
   ↓ (if error)
3. Check if referenced file exists in filestorage_file
   ↓ (if missing)
4. Re-upload QGIS project or missing files
   ↓
5. Check job status to see if processing succeeded
   ↓
6. Verify new project_details has valid layers
```

**See:** `QFIELDCLOUD_DATABASE_SCHEMA.md` → Section "How to Fix Map Display Issues"

---

## Example: Complete Project Investigation

Let's say you want to investigate project "VF_FT_Civil_Optical_Master_18-14-25":

### Step 1: Find the project
```sql
SELECT id, name FROM core_project WHERE name LIKE '%VF_FT_Civil%';
-- Result: 4db63ce5-e188-4887-95a7-52bd4b53df67
```

### Step 2: Get complete overview
```sql
-- Use query from USEFUL_DB_QUERIES.sql → Section 1.3
SELECT
    p.id, p.name, u.username,
    p.project_details->>'crs',
    (SELECT COUNT(*) FROM filestorage_file WHERE project_id = p.id) as files
FROM core_project p
JOIN core_user u ON p.owner_id = u.id
WHERE p.id = '4db63ce5-e188-4887-95a7-52bd4b53df67';
```

### Step 3: Check all layers
```sql
-- Use query from USEFUL_DB_QUERIES.sql → Section 2.1
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer_name,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as is_valid
FROM core_project
WHERE id = '4db63ce5-e188-4887-95a7-52bd4b53df67';
```

### Step 4: Verify files
```sql
-- Use query from USEFUL_DB_QUERIES.sql → Section 3.1
SELECT name, pg_size_pretty(fv.size) as size
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = '4db63ce5-e188-4887-95a7-52bd4b53df67';
```

### Step 5: Check recent activity
```sql
-- Use query from USEFUL_DB_QUERIES.sql → Section 4.1
SELECT created_at, last_status, content->>'localLayerName' as layer
FROM core_delta
WHERE project_id = '4db63ce5-e188-4887-95a7-52bd4b53df67'
ORDER BY created_at DESC
LIMIT 10;
```

**Complete example queries available in:** `USEFUL_DB_QUERIES.sql` → Section 11 (Usage Examples)

---

## Files Summary

| File | Size | Purpose | When to Use |
|------|------|---------|-------------|
| `QUICK_REFERENCE.md` | 8.3 KB | Quick lookup | Daily tasks, reminders |
| `QFIELDCLOUD_DATABASE_SCHEMA.md` | 23 KB | Complete guide | Deep understanding |
| `DATABASE_SCHEMA_VISUAL.txt` | 34 KB | Visual diagrams | Understanding relationships |
| `USEFUL_DB_QUERIES.sql` | 24 KB | Ready queries | Copy-paste SQL |

**Total documentation:** ~90 KB, 4 files

---

## Database Connection

### From local machine (via SSH):
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db \
  -c 'SELECT id, name FROM core_project LIMIT 5;' --pset pager=off"
```

### From VPS:
```bash
# Connect first
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Then enter PostgreSQL
docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db
```

### Inside PostgreSQL:
```sql
-- List tables
\dt

-- Describe table
\d+ core_project

-- Run query
SELECT * FROM core_project LIMIT 5;

-- Quit
\q
```

---

## Important Notes

1. **Always backup before running UPDATE queries!**
2. The database stores metadata and references - actual spatial data is in .gpkg files
3. `project_details` JSONB is auto-populated when project is uploaded/processed
4. Layer `filename` in `project_details` must exactly match `filestorage_file.name`
5. PostGIS geometry columns in `core_delta` are auto-populated from JSONB via triggers
6. File storage path format: `{file_storage}/{project_id}/{filename}`

---

## Next Steps

1. **Read QUICK_REFERENCE.md** - Get familiar with basic operations
2. **Connect to database** - Try the example queries
3. **Pick a project** - Run diagnostic queries on your actual projects
4. **Dive deeper** - Read QFIELDCLOUD_DATABASE_SCHEMA.md for full understanding
5. **Use queries** - Copy from USEFUL_DB_QUERIES.sql as needed

---

## Support

For questions about:
- **Schema structure** → See `QFIELDCLOUD_DATABASE_SCHEMA.md`
- **Visual relationships** → See `DATABASE_SCHEMA_VISUAL.txt`
- **Specific queries** → See `USEFUL_DB_QUERIES.sql`
- **Quick answers** → See `QUICK_REFERENCE.md`

All documentation is based on actual database inspection performed on 2025-11-18.

---

**Database:** `qfieldcloud_db` on Hostinger VPS (72.61.166.168)
**Generated by:** Claude Code (QField Operations Agent)
**Date:** 2025-11-18
