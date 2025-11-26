# QFieldCloud Database Quick Reference

**Last Updated:** 2025-11-18 16:50 UTC

## Production Connection

### Direct Remote Access
```bash
# Direct connection from anywhere
psql -h srv1083126.hstgr.cloud -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db
# Password: c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753
```

### Via SSH (from VPS)
```bash
# SSH to VPS
ssh root@srv1083126.hstgr.cloud
# or: ssh root@72.61.166.168

# Enter PostgreSQL
cd /opt/qfieldcloud
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db

# Quick query from SSH
ssh root@srv1083126.hstgr.cloud \
  "cd /opt/qfieldcloud && docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db \
  -c 'SELECT id, name FROM core_project LIMIT 5;'"
```

### Connection String
```
postgresql://qfieldcloud_db_admin:c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753@srv1083126.hstgr.cloud:5433/qfieldcloud_db
```

## Database Info

- **Host:** srv1083126.hstgr.cloud (72.61.166.168)
- **Port:** 5433 (external) / 5432 (internal)
- **Database:** `qfieldcloud_db`
- **User:** `qfieldcloud_db_admin`
- **PostgreSQL:** 13.5
- **PostGIS:** 3.1
- **Application Tables:** 52
- **Current Projects:** 11
- **Active Users:** 23
- **Total Files:** 4,844
- **Total Deltas:** 630

## Critical Table for Map Display

**`core_project.project_details`** (JSONB) - This is the MOST IMPORTANT field!

Contains:
- `crs` - Coordinate reference system (e.g., "EPSG:4326")
- `extent` - Map bounds (WKT polygon)
- `layers_by_id` - All layer definitions with:
  - `name` - Layer name
  - `filename` - File path (must match `filestorage_file.name`)
  - `is_valid` - **Must be `true`**
  - `error_code` - **Must be `"no_error"`**
  - `crs` - Layer CRS (should match project CRS)
  - `wkb_type` - Geometry type (1=Point, 3=Polygon, 6=MultiPolygon, etc.)

## 5-Minute Diagnostic

```sql
-- 1. Find your project
SELECT id, name FROM core_project WHERE name ILIKE '%search%';

-- 2. Check layer validity (replace UUID)
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as valid,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'error_code' as error
FROM core_project
WHERE id = 'YOUR-UUID';

-- 3. Verify files exist
SELECT name, pg_size_pretty(fv.size) as size
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = 'YOUR-UUID';

-- 4. Check for invalid layers
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'error_message' as error
FROM core_project
WHERE id = 'YOUR-UUID'
  AND project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' = 'false';
```

## Common Issues & Fixes

### Layers Not Displaying

**Check:**
```sql
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as valid
FROM core_project WHERE id = 'YOUR-UUID';
```

**Fix:** Re-upload QGIS project if `is_valid = false`

### Wrong Map Extent

**Check:**
```sql
SELECT project_details->>'extent' FROM core_project WHERE id = 'YOUR-UUID';
```

**Fix:**
```sql
UPDATE core_project
SET project_details = jsonb_set(
    project_details,
    '{extent}',
    '"Polygon ((min_x min_y, max_x min_y, max_x max_y, min_x max_y, min_x min_y))"'
)
WHERE id = 'YOUR-UUID';
```

### Missing Files

**Check:**
```sql
WITH layer_files AS (
    SELECT
        regexp_replace(
            project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'filename',
            '^.*/files/', ''
        ) as expected
    FROM core_project
    WHERE id = 'YOUR-UUID'
)
SELECT lf.expected, f.name as actual
FROM layer_files lf
LEFT JOIN filestorage_file f ON f.project_id = 'YOUR-UUID' AND f.name = lf.expected;
```

**Fix:** Re-upload missing files

## Key Tables Reference

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `core_project` | Project metadata | `project_details`, `the_qgis_file_name` |
| `filestorage_file` | File registry | `name`, `project_id`, `latest_version_id` |
| `filestorage_fileversion` | File storage | `content` (path), `size`, checksums |
| `core_delta` | Data changes | `new_geom`, `old_geom`, `content`, `last_status` |
| `core_job` | Background jobs | `type`, `status`, `output` |
| `core_user` | Users | `username`, `email` |
| `core_projectcollaborator` | Access control | `role`, `collaborator_id` |

## Geometry Types (wkb_type)

- `1` - Point
- `2` - LineString
- `3` - Polygon
- `4` - MultiPoint
- `5` - MultiLineString
- `6` - MultiPolygon
- `7` - GeometryCollection

## File Types

- `1` - Project files (.qgs, .gpkg, images, etc.)
- `2` - Package/export files (generated .zip)

## Delta Status Values

- `pending` - Waiting to be applied
- `applied` - Successfully applied to source file
- `conflict` - Conflicting changes detected
- `error` - Failed to apply

## Job Types

- `package` - Create downloadable package
- `process_projectfile` - Process uploaded QGIS project
- `apply_delta` - Apply deltas to source files

## Job Status Values

- `pending` - Waiting to start
- `started` - Currently running
- `finished` - Completed successfully
- `failed` - Failed with error

## Collaborator Roles

- `admin` - Full control (delete, manage collaborators)
- `manager` - Manage collaborators, edit settings
- `editor` - Edit data, upload files
- `reporter` - Submit data changes
- `reader` - View only

## PostgreSQL Commands

```sql
\l              -- List databases
\dt             -- List tables
\d+ table_name  -- Describe table
\dn             -- List schemas
\dx             -- List extensions
\q              -- Quit
\?              -- Help
```

## Important Notes

1. **Always backup before UPDATE queries!**
2. The `project_details` JSONB field is parsed when project is uploaded/processed
3. Layer `filename` must exactly match `filestorage_file.name`
4. All layers should use same CRS as project for best compatibility
5. PostGIS geometry columns (`new_geom`, `old_geom`) are auto-populated from JSONB content
6. File storage path format: `{file_storage}/{project_id}/{filename}`

## Get Help

- **Full schema:** See `QFIELDCLOUD_DATABASE_SCHEMA.md`
- **Visual diagram:** See `DATABASE_SCHEMA_VISUAL.txt`
- **Ready queries:** See `USEFUL_DB_QUERIES.sql`

## Example: Complete Project Check

```sql
-- Replace YOUR-UUID with actual project ID

-- 1. Project overview
SELECT
    p.id, p.name, u.username,
    p.project_details->>'crs' as crs,
    (SELECT COUNT(*) FROM filestorage_file WHERE project_id = p.id) as files,
    (SELECT COUNT(*) FROM core_delta WHERE project_id = p.id AND last_status='pending') as pending_deltas
FROM core_project p
JOIN core_user u ON p.owner_id = u.id
WHERE p.id = 'YOUR-UUID';

-- 2. Layer health check
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer_name,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as is_valid,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'error_code' as error_code
FROM core_project
WHERE id = 'YOUR-UUID';

-- 3. File verification
SELECT f.name, pg_size_pretty(fv.size) as size, fv.uploaded_at
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = 'YOUR-UUID'
ORDER BY f.name;

-- 4. Recent activity
SELECT created_at, last_status, content->>'localLayerName' as layer
FROM core_delta
WHERE project_id = 'YOUR-UUID'
ORDER BY created_at DESC
LIMIT 10;
```

## Data Flow Summary

```
User Upload
    ↓
core_project (created)
    ↓
core_job (process_projectfile)
    ↓
filestorage_file + fileversion (files stored)
    ↓
core_project.project_details (populated with layers)
    ↓
core_packagejob (create download package)
    ↓
QField App (downloads & displays map)

User Edit in QField
    ↓
core_delta (change recorded)
    ↓
core_applyjob (apply to source)
    ↓
filestorage_fileversion (new version)
    ↓
Other users sync & see change
```

## Where Data Lives

- **Project metadata:** `core_project` table
- **Layer definitions:** `core_project.project_details` JSONB field
- **Actual .gpkg/.qgs files:** File system (referenced by `filestorage_fileversion.content`)
- **Spatial changes:** `core_delta` table (both JSONB and PostGIS geometry columns)
- **Not in database:** Actual feature geometry from .gpkg (stored in GeoPackage files)

The database stores metadata, configuration, and incremental changes - not the full spatial dataset!
