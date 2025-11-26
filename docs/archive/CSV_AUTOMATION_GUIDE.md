# QFieldCloud CSV Automation Guide

## Quick Summary

**Key Finding:** QFieldCloud has **NO native CSV import**. All data layers must be defined in QGIS Desktop and uploaded as `.qgs` project files with associated `.gpkg` (GeoPackage) files.

## Production Database (LIVE)

```bash
Host: 72.61.166.168 (srv1083126.hstgr.cloud)
Port: 5433
Database: qfieldcloud_db
User: qfieldcloud_db_admin
Password: c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753
URL: https://qfield.fibreflow.app

# Quick connect
PGPASSWORD=c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753 \
  psql -h 72.61.166.168 -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db
```

**Live Stats (2025-11-18):**
- 11 active projects
- 23 users
- 4,844 files
- 630 deltas (latest: today 13:49)
- Active projects: VF_FT_Civil_Optical_Master, LAW_Pole_Audit

## Three Approaches to CSV → Map View

### Option 1: QGIS Desktop (Recommended)

**Best for:** Initial project setup, new layers, complete control

```
CSV File
  ↓
QGIS Desktop: Import CSV → GeoPackage
  ↓
Configure: Symbology, Forms, CRS
  ↓
Save: .qgs project file
  ↓
Upload to QFieldCloud: .qgs + .gpkg
  ↓
QFieldCloud: Processes → project_details
  ↓
QField App: Downloads & displays map
```

**Steps:**
1. QGIS: Layer → Add Delimited Text Layer → Select CSV
2. Export layer as GeoPackage (.gpkg)
3. Configure symbology, attribute forms
4. Save project as .qgs
5. Upload both files to QFieldCloud
6. Wait for ProcessProjectfileJob to complete

**Database Impact:**
- `filestorage_file` - Registers .qgs and .gpkg
- `filestorage_fileversion` - Stores file paths
- `core_job` - Creates ProcessProjectfileJob
- `core_project.project_details` - Updated with layer metadata (JSONB)

### Option 2: Delta API (For Updates)

**Best for:** Updating existing layers, automation scripts, incremental changes

```python
import requests
from datetime import datetime

# Delta payload
delta = {
    "version": "1.0",
    "deltas": [{
        "uuid": f"auto-{datetime.now().isoformat()}",
        "method": "create",  # or "patch", "delete"
        "localLayerId": "layer-uuid-from-project-details",
        "sourceLayerId": "layer-uuid-from-project-details",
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
    }]
}

# Submit to QFieldCloud
response = requests.post(
    f"https://qfield.fibreflow.app/api/v1/projects/{project_id}/deltas/",
    headers={"Authorization": f"Token {api_token}"},
    json=delta
)
```

**Database Impact:**
- `core_delta` - New delta record
- `core_applyjob` - Job to apply delta
- `core_applyjobdelta` - Links job to deltas
- `filestorage_fileversion` - New .gpkg version
- `core_project.data_last_updated_at` - Updated

### Option 3: Direct PostGIS (Advanced)

**Best for:** Large datasets, real-time queries, advanced spatial operations

```bash
# Import CSV to PostGIS
ogr2ogr -f PostgreSQL \
  PG:"host=72.61.166.168 port=5433 dbname=user_geodb user=user_admin password=xxx" \
  -nln pon_data \
  -oo X_POSSIBLE_NAMES=longitude \
  -oo Y_POSSIBLE_NAMES=latitude \
  data.csv

# Then in QGIS:
# 1. Add PostGIS connection to user's geodb
# 2. Add layer from PostGIS table
# 3. Save .qgs project
# 4. Upload to QFieldCloud
```

**Database Impact:**
- `core_geodb` - User's geodb connection info
- User's geodb tables - Actual spatial data
- `core_project.project_details` - PostGIS layer references

## Critical Database Fields

### `core_project.project_details` (JSONB)

This is THE most important field for map display:

```json
{
  "crs": "EPSG:4326",
  "extent": "Polygon (...)",
  "layers_by_id": {
    "layer-uuid": {
      "id": "layer-uuid",
      "name": "PON_Data",
      "filename": "/files/data.gpkg",
      "crs": "EPSG:4326",
      "is_valid": true,              // MUST be true
      "error_code": "no_error",      // MUST be "no_error"
      "wkb_type": 1,                 // 1=Point, 3=Line, 6=MultiPolygon
      "qfc_source_data_pk_name": "fid"
    }
  }
}
```

**Checklist for map display:**
- ✅ `is_valid: true`
- ✅ `error_code: "no_error"`
- ✅ `filename` matches `filestorage_file.name`
- ✅ File exists in storage (S3/MinIO)
- ✅ CRS is consistent
- ✅ Primary key field exists

## Verification Queries

```sql
-- Check project layers
SELECT
    name,
    jsonb_pretty(project_details->'layers_by_id') as layers
FROM core_project
WHERE name = 'your-project';

-- Check if layer files exist
SELECT
    f.name,
    fv.size,
    fv.content as storage_path
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = 'project-uuid';

-- Check recent deltas
SELECT
    created_at,
    content->>'method' as method,
    content->>'localLayerName' as layer,
    last_status
FROM core_delta
WHERE project_id = 'project-uuid'
ORDER BY created_at DESC
LIMIT 10;

-- Check processing jobs
SELECT
    type,
    status,
    created_at,
    finished_at,
    output
FROM core_job
WHERE project_id = 'project-uuid'
ORDER BY created_at DESC
LIMIT 5;
```

## Automation Script Template

```python
#!/usr/bin/env python3
"""
CSV to QFieldCloud automation
"""
import pandas as pd
import geopandas as gpd
import requests

def csv_to_qfield(csv_path, project_id, api_token):
    # 1. Read CSV
    df = pd.read_csv(csv_path)

    # 2. Convert to GeoDataFrame
    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df.longitude, df.latitude),
        crs="EPSG:4326"
    )

    # 3. Save as GeoPackage
    gdf.to_file("/tmp/data.gpkg", driver="GPKG", layer="data")

    # 4. Create QGIS project (use pyqgis)
    # ... create .qgs file ...

    # 5. Upload to QFieldCloud
    upload_file(project_id, "/tmp/project.qgs", api_token)
    upload_file(project_id, "/tmp/data.gpkg", api_token)

def upload_file(project_id, file_path, api_token):
    url = f"https://qfield.fibreflow.app/api/v1/projects/{project_id}/files/"
    with open(file_path, 'rb') as f:
        response = requests.post(
            url,
            headers={"Authorization": f"Token {api_token}"},
            files={"file": f}
        )
    return response.json()
```

## Troubleshooting

| Issue | Check | Fix |
|-------|-------|-----|
| Layers not showing | `project_details.layers_by_id[].is_valid` | Re-upload .qgs |
| Wrong coordinates | CSV column mapping | Verify X/Y in QGIS import |
| Missing data | `filestorage_fileversion.content` | Check file storage path |
| Geometry errors | `wkb_type` vs actual geometry | Ensure consistent geometry type |

## Key Tables

| Table | Purpose |
|-------|---------|
| `core_project` | Project metadata, **project_details** JSONB |
| `filestorage_file` | File registry |
| `filestorage_fileversion` | File storage paths |
| `core_delta` | Data changes |
| `core_job` | Background processing |
| `core_geodb` | User PostGIS databases |

## Resources

- **GitHub:** https://github.com/opengisch/QFieldCloud
- **API Docs:** https://qfield.fibreflow.app/swagger/
- **QField Docs:** https://docs.qfield.org
- **Full Schema:** See QFIELDCLOUD_DATABASE_SCHEMA.md

---

**Last Updated:** 2025-11-18
**Source:** GitHub opengisch/QFieldCloud + Production Database Analysis
