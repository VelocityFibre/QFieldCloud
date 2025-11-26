# QFieldCloud Database Schema Documentation

## Overview

QFieldCloud uses a single PostgreSQL 13 database with PostGIS 3.1.4 extensions for spatial data management. The database is named `qfieldcloud_db` and contains all project metadata, spatial data changes, file references, and user/collaboration information.

## Production Database Connection (LIVE)

**Production VPS (srv1083126.hstgr.cloud):**
- **Public URL:** https://qfield.fibreflow.app
- **IP Address:** 72.61.166.168
- **SSH Access:** `ssh root@srv1083126.hstgr.cloud` or `ssh root@72.61.166.168`

**Database Connection Details:**
- **Host:** 72.61.166.168 (or srv1083126.hstgr.cloud)
- **Port:** 5433
- **Database:** qfieldcloud_db
- **User:** qfieldcloud_db_admin
- **Password:** c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753
- **PostGIS Version:** 3.1.4
- **Extensions:** postgis, postgis_tiger_geocoder, postgis_topology, btree_gist, fuzzystrmatch

**Production Database Stats (as of 2025-11-18):**
- ✅ **11 active projects** (most recent: today at 12:46 PM)
- ✅ **23 users** (JacquesW last login: Nov 13)
- ✅ **4,844 files** (latest: 5 photos uploaded in last hour)
- ✅ **630 deltas** (latest: today at 13:49)
- ✅ All projects have layer configurations
- ✅ Active field work: "VF_FT_Civil_Optical_Master" & "LAW_Pole_Audit" projects

**Recent Activity Examples:**
- Latest photo upload: 13:52:18 (5 min ago - 2025-11-18)
- Latest delta: 13:49:56 (8 min ago - 2025-11-18)
- Active project: LAW_Pole_Audit with pole inspection photos

**Remote Database Connection:**
```bash
# Direct PostgreSQL connection (from outside VPS)
PGPASSWORD=c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753 psql \
  -h 72.61.166.168 \
  -p 5433 \
  -U qfieldcloud_db_admin \
  -d qfieldcloud_db

# Via SSH tunnel (more secure)
ssh -L 5433:localhost:5433 root@srv1083126.hstgr.cloud
psql -h localhost -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db
```

---

## Database Architecture: Data Flow from Project Creation to Map Display

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        PROJECT CREATION FLOW                            │
└─────────────────────────────────────────────────────────────────────────┘

1. USER UPLOADS PROJECT
   ↓
2. core_project (Creates project record with metadata)
   ↓
3. core_job (Creates ProcessProjectFileJob)
   ↓
4. filestorage_file + filestorage_fileversion (Stores .qgs and .gpkg files)
   ↓
5. core_project.project_details (Stores parsed layer metadata as JSONB)
   ↓
6. core_packagejob (Packages project for download)
   ↓
7. QFIELD APP DISPLAYS MAP using project_details layer configuration

┌─────────────────────────────────────────────────────────────────────────┐
│                     DATA SYNCHRONIZATION FLOW                           │
└─────────────────────────────────────────────────────────────────────────┘

1. USER EDITS FEATURE IN QFIELD APP
   ↓
2. core_delta (Stores change with geometry in new_geom/old_geom)
   ↓
3. core_applyjob (Job to apply delta to source file)
   ↓
4. core_applyjobdelta (Links apply job to deltas)
   ↓
5. filestorage_fileversion (New version of .gpkg file created)
   ↓
6. core_project.data_last_updated_at (Updated timestamp)
```

---

## Core Tables for Map Display

### 1. **core_project** - Main Project Table

**Purpose:** Stores project metadata, configuration, and layer information critical for map display.

**Key Columns for Map Display:**
```sql
id                    UUID          -- Primary identifier
name                  VARCHAR(255)  -- Project name
owner_id              INTEGER       -- Links to core_user
the_qgis_file_name    TEXT          -- Name of .qgs project file
project_details       JSONB         -- CRITICAL: Contains layer definitions, CRS, extent
is_public             BOOLEAN       -- Visibility
data_last_updated_at  TIMESTAMP     -- Last data modification
```

**The `project_details` JSONB Structure:**
```json
{
  "crs": "EPSG:4326",                    // Coordinate Reference System
  "extent": "Polygon (...)",             // Map extent (WKT polygon)
  "data_dirs": [],                       // Additional data directories
  "layers_by_id": {
    "layer_id_uuid": {
      "id": "layer_id_uuid",
      "name": "Layer Name",
      "type": 0,                         // 0=Vector, 1=Raster
      "type_name": "Vector",
      "filename": "/path/to/file.gpkg",  // File reference
      "crs": "EPSG:4326",
      "is_valid": true,
      "wkb_type": 6,                     // Geometry type (1=Point, 3=Line, 6=MultiPolygon, etc.)
      "provider_name": "ogr",
      "qfs_action": "copy",              // QFieldSync action
      "qfs_cloud_action": "offline",     // Cloud sync behavior
      "qfc_source_data_pk_name": "fid",  // Primary key field name
      "error_code": "no_error",
      "error_message": "",
      "is_localized": false
    }
  }
}
```

**Critical for Map Display:**
- `project_details.crs` - Determines map projection
- `project_details.extent` - Initial map view bounds
- `project_details.layers_by_id` - All layer definitions
- Each layer's `filename` must match a file in `filestorage_file`
- Each layer's `is_valid: true` and `error_code: "no_error"` for proper display

---

### 2. **filestorage_file** - File Registry

**Purpose:** Tracks all files associated with a project (QGIS project files, GeoPackages, attachments).

**Schema:**
```sql
id                    SERIAL        -- File ID
name                  VARCHAR(255)  -- Filename (e.g., "PONs.gpkg")
file_type             SMALLINT      -- 1=Project file, 2=Package/export file
project_id            UUID          -- Links to core_project
latest_version_id     UUID          -- Links to filestorage_fileversion
latest_version_count  INTEGER       -- Version counter
uploaded_at           TIMESTAMP
uploaded_by_id        INTEGER       -- Links to core_user
package_job_id        UUID          -- Links to core_job if generated by packaging
```

**File Type Codes:**
- `1` - Project files (.qgs, .gpkg, images, etc.)
- `2` - Package/export files (generated .zip, etc.)

**Relationship:**
```
filestorage_file.name = "PONs.gpkg"
  ↓
filestorage_fileversion (stores actual file path and checksums)
  ↓
Referenced by project_details.layers_by_id[layer_id].filename
```

---

### 3. **filestorage_fileversion** - File Storage Details

**Purpose:** Stores actual file storage location and metadata for each version.

**Schema:**
```sql
id                UUID          -- Version ID
file_id           INTEGER       -- Links to filestorage_file
content           VARCHAR(1024) -- Storage path (e.g., "default/project_id/filename.gpkg")
etag              TEXT          -- Entity tag for caching
md5sum            BYTEA         -- MD5 checksum
sha256sum         BYTEA         -- SHA256 checksum
size              BIGINT        -- File size in bytes
file_storage      VARCHAR(100)  -- Storage backend ("default", "s3", etc.)
uploaded_at       TIMESTAMP
uploaded_by_id    INTEGER
```

**Storage Path Pattern:**
```
content = "{file_storage}/{project_id}/{filename}"
Example: "default/4db63ce5-e188-4887-95a7-52bd4b53df67/PONs.gpkg"
```

---

### 4. **core_delta** - Spatial Data Changes

**Purpose:** Stores incremental changes made to spatial features (edits from QField app).

**Schema:**
```sql
id                        UUID                   -- Delta ID
project_id                UUID                   -- Links to core_project
deltafile_id              UUID                   -- Logical grouping of deltas
created_by_id             INTEGER                -- User who made change
content                   JSONB                  -- Change details (old/new attributes)
new_geom                  GEOMETRY(Geometry,4326) -- New geometry (PostGIS)
old_geom                  GEOMETRY(Geometry,4326) -- Old geometry (PostGIS)
last_status               VARCHAR(32)            -- 'pending', 'applied', 'conflict', etc.
last_modified_pk          TEXT                   -- Primary key of modified feature
last_apply_attempt_at     TIMESTAMP
created_at                TIMESTAMP
updated_at                TIMESTAMP
client_id                 UUID                   -- Device identifier
```

**Delta Content JSONB Structure:**
```json
{
  "uuid": "delta-uuid",
  "method": "patch",              // "create", "patch", "delete"
  "localLayerId": "layer_uuid",
  "sourceLayerId": "layer_uuid",
  "localLayerName": "Poles",
  "localLayerCrs": "EPSG:4326",
  "localPk": "460",
  "sourcePk": "460",
  "old": {
    "geometry": "Point (18.988... -34.157...)",
    "attributes": {
      "fid": 460,
      "pon_no": "3",
      "label_1": "GRA.P.A294",
      // ... all attributes
    },
    "is_snapshot": true
  },
  "new": {
    "attributes": {
      "PolePlant": "Yes"  // Only changed attributes
    },
    "is_snapshot": false
  },
  "clientId": "device-uuid",
  "exportId": "export-uuid"
}
```

**Spatial Indexing:**
- `new_geom` and `old_geom` have GiST indexes for spatial queries
- Triggers automatically populate geometry columns from JSONB content

---

### 5. **core_job** - Background Processing

**Purpose:** Manages asynchronous jobs (packaging, processing, applying deltas).

**Schema:**
```sql
id                UUID          -- Job ID
type              VARCHAR(32)   -- 'package', 'process_projectfile', 'apply_delta'
status            VARCHAR(32)   -- 'pending', 'started', 'finished', 'failed'
project_id        UUID          -- Links to core_project
created_by_id     INTEGER       -- User who triggered
triggered_by_id   INTEGER       -- User who initiated (may differ for auto-jobs)
output            TEXT          -- Job execution logs
feedback          JSONB         -- Structured feedback/results
created_at        TIMESTAMP
started_at        TIMESTAMP
finished_at       TIMESTAMP
container_id      VARCHAR(64)   -- Docker container ID
```

**Job Types:**
- `package` - Create downloadable package (core_packagejob)
- `process_projectfile` - Process uploaded QGIS project
- `apply_delta` - Apply deltas to source files (core_applyjob)

**Job Flow for New Project:**
```
Upload .qgs file
  ↓
core_job (type='process_projectfile') created
  ↓
Parses .qgs, extracts layers, validates files
  ↓
Updates core_project.project_details with layer metadata
  ↓
core_packagejob created to prepare downloadable package
  ↓
core_project.last_package_job_id updated
```

---

### 6. **core_user** - User Management

**Purpose:** Stores user accounts (persons and organizations).

**Schema:**
```sql
id            SERIAL         -- User ID
username      VARCHAR(150)   -- Unique username
email         VARCHAR(254)   -- Email address
type          SMALLINT       -- 1=Person, 2=Organization, 3=Team
is_active     BOOLEAN
date_joined   TIMESTAMP
```

---

### 7. **core_projectcollaborator** - Access Control

**Purpose:** Manages project sharing and permissions.

**Schema:**
```sql
id                INTEGER       -- Collaborator record ID
project_id        UUID          -- Links to core_project
collaborator_id   INTEGER       -- Links to core_user
role              VARCHAR(10)   -- 'admin', 'manager', 'editor', 'reporter', 'reader'
created_at        TIMESTAMP
is_incognito      BOOLEAN
```

**Roles:**
- `admin` - Full control (delete project, manage collaborators)
- `manager` - Manage collaborators, edit settings
- `editor` - Edit data, upload files
- `reporter` - Submit data changes (deltas)
- `reader` - View only

---

## Database Relationships Diagram

```
┌─────────────────┐
│   core_user     │
│  (id, username) │
└────────┬────────┘
         │ owner_id
         ↓
┌─────────────────────────────┐
│     core_project            │◄──── project_id ──── core_projectcollaborator
│  (id, name, owner_id,       │
│   project_details JSONB)    │
└───────┬─────────────────────┘
        │ project_id
        ├────────────────────────┐
        ↓                        ↓
┌──────────────────┐    ┌───────────────────┐
│ filestorage_file │    │    core_delta     │
│  (id, name,      │    │ (id, content,     │
│   project_id)    │    │  new_geom,        │
└────┬─────────────┘    │  old_geom)        │
     │ latest_version_id└───────────────────┘
     ↓                           ↓ delta_id
┌──────────────────────┐  ┌────────────────────┐
│filestorage_fileversion│  │ core_applyjobdelta│
│ (id, content,        │  └─────────┬──────────┘
│  file_storage)       │            │ job_ptr_id
└──────────────────────┘            ↓
        ↑                   ┌───────────────┐
        │ file_ptr          │   core_job    │
        └───────────────────│ (id, type,    │
                            │  status)      │
                            └───┬───────────┘
                                │ (inheritance)
                                ├──────────────┬────────────────┐
                                ↓              ↓                ↓
                        core_packagejob  core_applyjob  core_processprojectfilejob
```

---

## What Controls Map Display in QField App?

### Critical Elements:

1. **Project Metadata** (`core_project`)
   - `project_details.crs` - Map projection
   - `project_details.extent` - Initial view bounds
   - `the_qgis_file_name` - QGIS project file name

2. **Layer Definitions** (`core_project.project_details.layers_by_id`)
   - Each layer must have:
     - `is_valid: true`
     - `error_code: "no_error"`
     - Valid `filename` matching `filestorage_file.name`
     - Correct `crs` (coordinate reference system)
     - Valid `wkb_type` for geometry

3. **File Availability** (`filestorage_file` + `filestorage_fileversion`)
   - Files must exist in storage backend
   - `filestorage_fileversion.content` must point to valid file path
   - File checksums (md5sum, sha256sum) must match

4. **Layer Configuration in .qgs File**
   - The actual `.qgs` XML file stored in `filestorage_file`
   - Contains symbology, labels, forms, relations
   - QField parses this to render map correctly

### Common Issues for Map Display:

| Issue | Where to Check | What to Update |
|-------|---------------|----------------|
| Layers not displaying | `core_project.project_details.layers_by_id` | Check `is_valid`, `error_code`, `filename` |
| Wrong extent/zoom | `core_project.project_details.extent` | Update extent polygon coordinates |
| Wrong projection | `core_project.project_details.crs` or layer CRS | Set correct EPSG code |
| Missing data | `filestorage_file` + `filestorage_fileversion` | Verify file exists in storage, check `content` path |
| Geometry type mismatch | Layer `wkb_type` | Ensure matches actual geometry in .gpkg |
| Symbology missing | .qgs file content | Re-upload corrected QGIS project file |

---

## Example Queries for Debugging Map Display

### 1. Check Project Configuration
```sql
SELECT
    id,
    name,
    the_qgis_file_name,
    project_details->>'crs' as crs,
    project_details->>'extent' as extent,
    data_last_updated_at
FROM core_project
WHERE id = 'your-project-uuid';
```

### 2. List All Layers in a Project
```sql
SELECT
    p.name as project_name,
    jsonb_object_keys(p.project_details->'layers_by_id') as layer_id,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' as layer_name,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'filename' as filename,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'is_valid' as is_valid,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'error_code' as error_code
FROM core_project p
WHERE p.id = 'your-project-uuid';
```

### 3. Check Files for a Project
```sql
SELECT
    f.id,
    f.name,
    f.file_type,
    fv.size,
    fv.content as storage_path,
    fv.file_storage,
    f.uploaded_at
FROM filestorage_file f
LEFT JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = 'your-project-uuid'
ORDER BY f.name;
```

### 4. Check for Invalid Layers
```sql
SELECT
    p.name as project,
    jsonb_object_keys(p.project_details->'layers_by_id') as layer_id,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' as layer_name,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'error_code' as error_code,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'error_message' as error_message
FROM core_project p
WHERE p.id = 'your-project-uuid'
  AND p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'is_valid' = 'false';
```

### 5. Verify Layer Files Exist in Storage
```sql
WITH layer_files AS (
    SELECT
        p.id as project_id,
        p.name as project_name,
        jsonb_object_keys(p.project_details->'layers_by_id') as layer_id,
        p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' as layer_name,
        regexp_replace(
            p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'filename',
            '^.*/files/', ''
        ) as expected_filename
    FROM core_project p
    WHERE p.id = 'your-project-uuid'
)
SELECT
    lf.*,
    f.id as file_id,
    f.name as actual_filename,
    CASE WHEN f.id IS NULL THEN 'MISSING' ELSE 'EXISTS' END as file_status
FROM layer_files lf
LEFT JOIN filestorage_file f ON lf.project_id = f.project_id AND lf.expected_filename = f.name;
```

### 6. Check Recent Deltas (Data Changes)
```sql
SELECT
    d.id,
    d.created_at,
    u.username,
    d.last_status,
    d.content->>'method' as method,
    d.content->>'localLayerName' as layer_name,
    d.content->'new'->'attributes' as new_attributes
FROM core_delta d
JOIN core_user u ON d.created_by_id = u.id
WHERE d.project_id = 'your-project-uuid'
ORDER BY d.created_at DESC
LIMIT 10;
```

### 7. Check Package Jobs
```sql
SELECT
    j.id,
    j.type,
    j.status,
    j.created_at,
    j.started_at,
    j.finished_at,
    j.output
FROM core_job j
WHERE j.project_id = 'your-project-uuid'
  AND j.type = 'package'
ORDER BY j.created_at DESC
LIMIT 5;
```

### 8. Get Complete Project Overview
```sql
SELECT
    p.id as project_id,
    p.name as project_name,
    u.username as owner,
    p.the_qgis_file_name,
    p.is_public,
    p.data_last_updated_at,
    (SELECT COUNT(*) FROM filestorage_file WHERE project_id = p.id) as file_count,
    (SELECT COUNT(*) FROM core_delta WHERE project_id = p.id) as delta_count,
    (SELECT COUNT(*) FROM core_projectcollaborator WHERE project_id = p.id) as collaborator_count,
    p.project_details->>'crs' as crs
FROM core_project p
JOIN core_user u ON p.owner_id = u.id
WHERE p.id = 'your-project-uuid';
```

---

## How to Fix Map Display Issues

### Scenario 1: Layers Not Appearing in QField

**Diagnosis:**
```sql
-- Check if layers are marked as valid
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer_name,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as is_valid,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'error_message' as error
FROM core_project
WHERE id = 'your-project-uuid';
```

**Solution:**
1. Check if `is_valid = false` - indicates layer parsing error
2. Check `error_message` for specific issue
3. Verify the .gpkg file exists in `filestorage_file`
4. Re-upload the QGIS project file if needed (triggers re-processing)

### Scenario 2: Wrong Map Extent/Location

**Diagnosis:**
```sql
SELECT
    project_details->>'extent' as extent,
    project_details->>'crs' as crs
FROM core_project
WHERE id = 'your-project-uuid';
```

**Solution:**
Update the extent in `project_details`:
```sql
UPDATE core_project
SET project_details = jsonb_set(
    project_details,
    '{extent}',
    '"Polygon ((min_x min_y, max_x min_y, max_x max_y, min_x max_y, min_x min_y))"'
)
WHERE id = 'your-project-uuid';
```

### Scenario 3: Missing Geometry/Empty Layers

**Diagnosis:**
```sql
-- Check if GPKG file exists and has data
SELECT
    f.name,
    fv.size,
    fv.content,
    f.uploaded_at
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = 'your-project-uuid'
  AND f.name LIKE '%.gpkg';
```

**Solution:**
1. Download the .gpkg file from storage (`filestorage_fileversion.content` path)
2. Open in QGIS and verify it contains data
3. If empty, re-upload or fix the source data
4. Trigger a new package job to regenerate

### Scenario 4: Coordinate Reference System Issues

**Diagnosis:**
```sql
-- Check CRS for project and layers
SELECT
    project_details->>'crs' as project_crs,
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'crs' as layer_crs
FROM core_project
WHERE id = 'your-project-uuid';
```

**Solution:**
Ensure all layers use the same CRS as the project. If mismatched, update in QGIS and re-upload.

---

## Database Connection Commands

### Connect to Database via Docker
```bash
# From VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Enter PostgreSQL
docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db

# Run queries
\dt                    -- List tables
\d+ core_project       -- Describe table
SELECT * FROM ...;     -- Query data
```

### Remote Query Execution
```bash
# Single query
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 \
  "docker exec qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db \
  -c 'SELECT id, name FROM core_project LIMIT 5;' --pset pager=off"
```

---

## CSV Data Import & Automation for Map View

### Key Finding: No Native CSV Import in QFieldCloud

**Important:** QFieldCloud does NOT have native CSV import functionality. The platform relies entirely on **QGIS project files (.qgs/.qgz)** to define layers and data sources.

### How Data Flows to Map View

```
┌──────────────────────────────────────────────────────────────────┐
│           CSV DATA → MAP VIEW WORKFLOW                           │
└──────────────────────────────────────────────────────────────────┘

Option 1: Pre-configured in QGIS Desktop
────────────────────────────────────────
1. QGIS Desktop: Import CSV → Convert to GeoPackage layer
2. QGIS Desktop: Configure layer symbology, forms, attributes
3. QGIS Desktop: Save project as .qgs/.qgz file
4. Upload to QFieldCloud: .qgs + .gpkg files
5. QFieldCloud: ProcessProjectfileJob extracts layers → project_details
6. QField App: Reads project_details → displays map

Option 2: Delta API (Update Existing Layers)
────────────────────────────────────────────
1. Existing project with configured layers
2. Python/API script: Submit deltas to core_delta table
3. QFieldCloud: ApplyJob applies deltas → updates .gpkg
4. QField App: Syncs deltas → updates map view

Option 3: Direct Database Import (Advanced)
───────────────────────────────────────────
1. User-specific geodb (core_geodb table)
2. Direct SQL: Import CSV → PostGIS table
3. QGIS Desktop: Connect to geodb → add PostGIS layer
4. Upload .qgs → QFieldCloud
5. Map view queries geodb tables directly
```

### Option 1: QGIS Desktop Preparation (Recommended)

**Step-by-step CSV to Map View:**

1. **In QGIS Desktop:**
   ```
   - Layer → Add Layer → Add Delimited Text Layer
   - Select CSV file, configure X/Y columns
   - Right-click layer → Export → Save Features As → GeoPackage
   - Configure layer: symbology, labels, attribute forms
   - Save project as .qgs
   ```

2. **Layer Configuration Checklist:**
   - ✅ Layer has valid geometry (Point, Line, Polygon)
   - ✅ CRS is set (e.g., EPSG:4326)
   - ✅ Primary key field defined (fid, id, etc.)
   - ✅ Symbology configured
   - ✅ Attribute forms set up (if needed)
   - ✅ Layer saved in GeoPackage format

3. **Upload to QFieldCloud:**
   ```bash
   # Files to upload:
   - project.qgs (QGIS project file)
   - data.gpkg (GeoPackage with CSV data)
   - Any additional files (images, PDFs, etc.)
   ```

4. **What Happens on Upload:**
   - File upload triggers `core_job` with type='process_projectfile'
   - Job extracts layer metadata from .qgs XML
   - Updates `core_project.project_details` JSONB field
   - Validates file references
   - Creates package job for QField download

5. **Verification Query:**
   ```sql
   -- Check if layers were extracted correctly
   SELECT
       jsonb_pretty(project_details->'layers_by_id') as layers
   FROM core_project
   WHERE name = 'your-project-name';
   ```

### Option 2: Delta API for Data Updates

**Use Case:** Automate updates to existing layers without re-uploading entire project.

**Delta Structure (JSONB):**
```json
{
  "uuid": "unique-delta-id",
  "method": "create",  // "create", "patch", "delete"
  "localLayerId": "layer-uuid-from-project-details",
  "sourceLayerId": "layer-uuid-from-project-details",
  "localLayerName": "PONs",
  "localLayerCrs": "EPSG:4326",
  "localPk": "new-feature-id",
  "sourcePk": "new-feature-id",
  "new": {
    "geometry": "Point (18.988 -34.157)",
    "attributes": {
      "fid": 1001,
      "name": "New PON",
      "type": "Optical"
    }
  },
  "clientId": "automation-script-uuid",
  "exportId": "export-session-uuid"
}
```

**Python Example for Delta Submission:**
```python
import requests
import json
from datetime import datetime

# QFieldCloud API endpoint
api_base = "https://qfield.fibreflow.app/api/v1"
project_id = "your-project-uuid"
token = "your-api-token"

# Delta payload
delta = {
    "version": "1.0",
    "deltas": [
        {
            "uuid": f"auto-{datetime.now().isoformat()}",
            "method": "create",
            "localLayerId": "layer-uuid",
            "sourceLayerId": "layer-uuid",
            "localLayerName": "PONs",
            "localLayerCrs": "EPSG:4326",
            "localPk": "1001",
            "sourcePk": "1001",
            "new": {
                "geometry": "Point (18.988 -34.157)",
                "attributes": {
                    "fid": 1001,
                    "pon_no": "PON-001",
                    "status": "Active"
                }
            },
            "clientId": "automation-script",
            "exportId": f"export-{datetime.now().timestamp()}"
        }
    ]
}

# Submit delta
response = requests.post(
    f"{api_base}/projects/{project_id}/deltas/",
    headers={
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    },
    json=delta
)

print(f"Delta submitted: {response.status_code}")
```

**Delta Workflow:**
1. Create delta JSON with new/updated features
2. POST to `/api/v1/projects/{project_id}/deltas/`
3. QFieldCloud creates `core_delta` record
4. Background `core_applyjob` applies delta to .gpkg file
5. `filestorage_fileversion` creates new version
6. Map view reflects changes on next sync

### Option 3: Direct PostGIS Database (Advanced)

**Concept:** Each user can have a personal PostGIS database (geodb) for storing spatial data.

**Tables Involved:**
- `core_geodb` - Stores database connection info
  - `username`, `dbname`, `hostname`, `port`
  - Each user gets isolated PostGIS database

**CSV Import to PostGIS:**
```bash
# 1. Create table from CSV
ogr2ogr -f PostgreSQL \
  PG:"host=72.61.166.168 port=5433 dbname=user_geodb user=user_geodb_admin password=xxx" \
  -nln pon_data \
  -oo X_POSSIBLE_NAMES=longitude \
  -oo Y_POSSIBLE_NAMES=latitude \
  data.csv

# 2. Or use SQL COPY
psql -h 72.61.166.168 -p 5433 -U user_geodb_admin -d user_geodb <<EOF
CREATE TABLE pon_data (
    id SERIAL PRIMARY KEY,
    pon_no VARCHAR(50),
    geom GEOMETRY(Point, 4326)
);

COPY pon_data(pon_no, latitude, longitude) FROM '/tmp/data.csv' CSV HEADER;

UPDATE pon_data SET geom = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326);
EOF
```

**Connect QGIS to PostGIS:**
1. Add PostGIS connection to user's geodb
2. Add layer from PostGIS table
3. Save .qgs project
4. Upload to QFieldCloud

**Advantage:**
- Direct database queries for large datasets
- Real-time data updates without file uploads
- Powerful spatial queries and analysis

**Disadvantage:**
- Requires user-specific database setup
- More complex configuration
- Not widely used in current QFieldCloud deployments

### Automation Strategy: CSV → Map View

**Recommended Approach:**

```python
#!/usr/bin/env python3
"""
Automate CSV import to QFieldCloud map view
"""
import geopandas as gpd
import pandas as pd
from qgis.core import *

def csv_to_qfield(csv_path, project_name, qfield_api_token):
    """
    Convert CSV to GeoPackage and upload to QFieldCloud
    """
    # 1. Read CSV with coordinates
    df = pd.read_csv(csv_path)

    # 2. Convert to GeoDataFrame
    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df.longitude, df.latitude),
        crs="EPSG:4326"
    )

    # 3. Save as GeoPackage
    gpkg_path = f"/tmp/{project_name}.gpkg"
    gdf.to_file(gpkg_path, driver="GPKG", layer="data")

    # 4. Create QGIS project programmatically
    project = QgsProject.instance()
    layer = QgsVectorLayer(gpkg_path, "CSV Data", "ogr")
    project.addMapLayer(layer)

    # 5. Configure layer symbology
    # ... (configure renderer, labels, etc.)

    # 6. Save .qgs file
    qgs_path = f"/tmp/{project_name}.qgs"
    project.write(qgs_path)

    # 7. Upload to QFieldCloud via API
    upload_to_qfield(qgs_path, gpkg_path, project_name, qfield_api_token)

def upload_to_qfield(qgs_path, gpkg_path, project_name, api_token):
    """Upload files to QFieldCloud"""
    # Create project
    # Upload .qgs file
    # Upload .gpkg file
    # Wait for processing job to complete
    pass
```

### Database Tables Modified During CSV Import

**Upload Flow:**
1. **filestorage_file** - Register .qgs and .gpkg files
2. **filestorage_fileversion** - Store file content paths
3. **core_job** - Create ProcessProjectfileJob
4. **core_project.project_details** - Updated with layer metadata
5. **core_packagejob** - Create package for QField download

**Delta Flow (for updates):**
1. **core_delta** - Insert new delta records
2. **core_applyjob** - Create job to apply deltas
3. **core_applyjobdelta** - Link deltas to job
4. **filestorage_fileversion** - New version of .gpkg created
5. **core_project.data_last_updated_at** - Updated timestamp

### Critical JSONB Fields for CSV Data

**Layer Definition in `project_details.layers_by_id`:**
```json
{
  "layer-uuid": {
    "id": "layer-uuid",
    "name": "PON_Data",
    "type": 0,                              // 0 = Vector
    "type_name": "Vector",
    "filename": "/files/data.gpkg",
    "crs": "EPSG:4326",
    "is_valid": true,                       // MUST be true
    "wkb_type": 1,                          // 1=Point, 3=Line, 6=MultiPolygon
    "provider_name": "ogr",
    "qfs_action": "copy",
    "qfs_cloud_action": "offline",
    "qfc_source_data_pk_name": "fid",      // Primary key field
    "error_code": "no_error",              // MUST be "no_error"
    "error_message": "",
    "is_localized": false,
    "valid_pk_exists": true
  }
}
```

**Checklist for Successful CSV Import:**
- ✅ `is_valid: true`
- ✅ `error_code: "no_error"`
- ✅ `filename` matches entry in `filestorage_file.name`
- ✅ `wkb_type` matches actual geometry in .gpkg
- ✅ `qfc_source_data_pk_name` is valid field in layer
- ✅ CRS is consistent across project and layers

### Troubleshooting CSV Import Issues

| Issue | Diagnosis | Solution |
|-------|-----------|----------|
| Layer not appearing | Check `project_details.layers_by_id[layer].is_valid` | Re-upload .qgs, verify .gpkg exists |
| Wrong coordinates | Check CSV lat/lon columns | Verify X/Y mapping in QGIS import |
| Missing attributes | Check `project_details` field list | Re-export .gpkg with all fields |
| Geometry errors | Check `wkb_type` in layer config | Ensure consistent geometry type in CSV |
| Primary key errors | Check `qfc_source_data_pk_name` | Add/configure fid or id field |

---

## Summary: Key Tables for Map Display

| Table | Purpose | Critical Columns |
|-------|---------|-----------------|
| `core_project` | Project metadata & layer definitions | `project_details` (JSONB with layers, CRS, extent) |
| `filestorage_file` | File registry | `name`, `project_id`, `latest_version_id` |
| `filestorage_fileversion` | Actual file storage | `content` (file path), `file_storage` |
| `core_delta` | Spatial data changes | `new_geom`, `old_geom`, `content` (JSONB), `last_status` |
| `core_job` | Background processing | `type`, `status`, `output`, `feedback` |
| `core_user` | User accounts | `id`, `username`, `type` |
| `core_projectcollaborator` | Access control | `project_id`, `collaborator_id`, `role` |

**The most critical field for map display is `core_project.project_details`** - this JSONB field contains all layer metadata that QField uses to render the map.
