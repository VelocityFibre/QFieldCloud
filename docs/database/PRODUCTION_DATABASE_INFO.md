# QField Production Database - VPS Configuration

**Last Updated:** 2025-11-18 14:00 UTC

---

## Production Environment (ACTIVE & LIVE)

### Server Details
- **Location:** srv1083126.hstgr.cloud (72.61.166.168)
- **Public URL:** https://qfield.fibreflow.app
- **Legacy URL:** https://srv1083126.hstgr.cloud
- **Deploy Directory:** /opt/qfieldcloud

### Database Connection (PostgreSQL 13 + PostGIS)

**Primary Database:**
- **Host:** srv1083126.hstgr.cloud (or 72.61.166.168)
- **Port:** 5433
- **Database:** qfieldcloud_db
- **User:** qfieldcloud_db_admin
- **Password:** c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753

**Connection String:**
```
postgresql://qfieldcloud_db_admin:c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753@srv1083126.hstgr.cloud:5433/qfieldcloud_db
```

**psql Command:**
```bash
psql -h srv1083126.hstgr.cloud -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db
```

**Connection via SSH + Docker:**
```bash
ssh root@srv1083126.hstgr.cloud
cd /opt/qfieldcloud
docker compose exec db psql -U qfieldcloud_db_admin -d qfieldcloud_db
```

---

## Current Production Statistics (as of 2025-11-18 14:00)

| Metric | Count | Latest Activity |
|--------|-------|----------------|
| **Projects** | 11 | 2025-11-18 12:46 PM |
| **Users** | 23 | JacquesW (Nov 13, 2025) |
| **Files** | 4,844 | 2025-11-18 13:52:18 |
| **Deltas** | 630 | 2025-11-18 13:49:56 |
| **Application Tables** | 52 | Full schema |

### Active Projects (Last 5)
1. **VF_FT_Civil_Optical_Master_18-14-25** - Updated: 2025-11-18 12:46
2. **LAW_Pole_Audit** - Updated: 2025-11-17 11:08 (VERY ACTIVE)
3. **VF_FT_Civil_Optical_Master_17-14-25V1** - Updated: 2025-11-17 10:58
4. **VF_FT_Civil_Optical_Master_17-14-25** - Updated: 2025-11-17 10:46
5. **VF_FT_Civil_Optical_Master_11-14-25** - Updated: 2025-11-14 12:11

### Recent File Uploads (Last 5)
```
11574 | law-poles_20251118133306002.JPG | LAW_Pole_Audit | 2025-11-18 13:52:18
11573 | law-poles_20251118133406602.JPG | LAW_Pole_Audit | 2025-11-18 13:51:57
11572 | law-poles_20251118133542823.JPG | LAW_Pole_Audit | 2025-11-18 13:51:41
11571 | law-poles_20251118133903869.JPG | LAW_Pole_Audit | 2025-11-18 13:51:19
11570 | law-poles_20251118133935554.JPG | LAW_Pole_Audit | 2025-11-18 13:51:06
```

### Recent Active Users (Top 10)
```
JacquesW         - Last login: 2025-11-13 12:32
Jaun             - Last login: 2025-11-10 07:13
Hein             - Last login: 2025-10-30 18:56
ReynardActivations - Last login: 2025-10-30 14:44
Wian             - Last login: 2025-10-28 11:12
admin            - Last login: 2025-10-24 15:19
```

---

## Database Schema

### Core Tables (19 tables)

#### 1. **core_project** - Project Management
Main table for QField projects.

**Key Columns:**
```sql
id                       UUID PRIMARY KEY
name                     VARCHAR(255) - Project name
description              TEXT
owner_id                 INTEGER - Links to core_user
the_qgis_file_name       TEXT - Main QGIS project file
project_details          JSONB - Layer metadata and configuration
is_public                BOOLEAN
created_at               TIMESTAMP
updated_at               TIMESTAMP
data_last_updated_at     TIMESTAMP
data_last_packaged_at    TIMESTAMP
file_storage_bytes       BIGINT
```

**Relationships:**
- `owner_id` → `core_user.id`
- `last_package_job_id` → `core_packagejob.id`
- Has many: files, deltas, jobs, collaborators

**Sample Query:**
```sql
SELECT id, name, owner_id, the_qgis_file_name,
       CASE WHEN project_details IS NULL THEN 'EMPTY' ELSE 'HAS LAYERS' END
FROM core_project ORDER BY updated_at DESC;
```

---

#### 2. **core_delta** - Spatial Data Changes
Stores geometry edits and field data changes from QField mobile app.

**Key Columns:**
```sql
id                       UUID PRIMARY KEY
project_id               UUID - Links to core_project
deltafile_id             UUID - Groups related deltas
client_id                UUID - Device/client identifier
content                  JSONB - Delta payload {method, feature data}
last_status              VARCHAR(32) - pending/applied/conflict/error
last_feedback            JSONB
last_modified_pk         TEXT - Primary key of modified feature
created_by_id            INTEGER - User who created delta
created_at               TIMESTAMP
updated_at               TIMESTAMP
new_geom                 GEOMETRY(Geometry, 4326) - New geometry
old_geom                 GEOMETRY(Geometry, 4326) - Original geometry
last_apply_attempt_at    TIMESTAMP
last_apply_attempt_by_id INTEGER
```

**Status Values:**
- `pending` - Not yet processed
- `started` - Processing in progress
- `applied` - Successfully applied to data
- `conflict` - Merge conflict detected
- `error` - Failed to apply
- `ignored` - Skipped intentionally
- `unpermitted` - Insufficient permissions

**Spatial Indexes:**
```sql
CREATE INDEX core_delta_new_geom_idx ON core_delta USING GIST (new_geom);
CREATE INDEX core_delta_old_geom_idx ON core_delta USING GIST (old_geom);
```

**Triggers:**
- `core_delta_geom_insert_trigger` - Extracts geometry from JSONB content on insert
- `core_delta_geom_update_trigger` - Updates geometry when content changes

**Sample Query:**
```sql
-- Get recent deltas with geometries
SELECT id, project_id, last_status, created_at,
       ST_AsText(ST_Centroid(new_geom)) as location
FROM core_delta
WHERE new_geom IS NOT NULL
ORDER BY created_at DESC LIMIT 10;
```

---

#### 3. **filestorage_file** - File Metadata
Tracks all files uploaded to projects.

**Key Columns:**
```sql
id                   INTEGER PRIMARY KEY
name                 VARCHAR(255) - File name
file_type            SMALLINT - Type of file
project_id           UUID - Links to core_project
uploaded_at          TIMESTAMP
uploaded_by_id       INTEGER - Links to core_user
created_at           TIMESTAMP
latest_version_id    UUID - Links to filestorage_fileversion
latest_version_count INTEGER
package_job_id       UUID
```

**File Types:**
- 0 = PROJECT_FILE (QGIS project files)
- 1 = ATTACHMENT (Photos, documents)
- 2 = PACKAGE_FILE (Packaged offline data)

**Relationships:**
- `project_id` → `core_project.id`
- `uploaded_by_id` → `core_user.id`
- `latest_version_id` → `filestorage_fileversion.id`

---

#### 4. **filestorage_fileversion** - File Version Storage
Stores actual file versions and S3/MinIO paths.

**Key Columns:**
```sql
id             UUID PRIMARY KEY
file_id        INTEGER - Links to filestorage_file
content        VARCHAR(1024) - S3/MinIO storage path
etag           TEXT
md5sum         BYTEA
sha256sum      BYTEA
size           BIGINT - File size in bytes
uploaded_at    TIMESTAMP
uploaded_by_id INTEGER
created_at     TIMESTAMP
file_storage   VARCHAR(100) - Storage backend name
legacy_id      TEXT
```

**Sample Query:**
```sql
-- Get file details with versions
SELECT f.id, f.name, f.file_type, fv.size, fv.content as storage_path,
       p.name as project_name
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
JOIN core_project p ON f.project_id = p.id
ORDER BY f.uploaded_at DESC LIMIT 10;
```

---

#### 5. **core_user** - User Accounts
Main user/organization/team table.

**Key Columns:**
```sql
id                  INTEGER PRIMARY KEY
username            VARCHAR(150) UNIQUE
email               VARCHAR(254)
first_name          VARCHAR(150)
last_name           VARCHAR(150)
is_active           BOOLEAN
is_staff            BOOLEAN
is_superuser        BOOLEAN
date_joined         TIMESTAMP
last_login          TIMESTAMP
type                VARCHAR(20) - PERSON/ORGANIZATION/TEAM
```

**User Types:**
- `PERSON` - Individual user
- `ORGANIZATION` - Company/group
- `TEAM` - Sub-group within organization

---

#### 6. **core_job** - Background Jobs
Tracks async processing jobs (packaging, delta apply, etc.).

**Key Columns:**
```sql
id               UUID PRIMARY KEY
type             VARCHAR(50) - package/delta_apply/process_projectfile
status           VARCHAR(50) - pending/queued/started/finished/failed
project_id       UUID
created_by_id    INTEGER
triggered_by_id  INTEGER
created_at       TIMESTAMP
started_at       TIMESTAMP
finished_at      TIMESTAMP
docker_started_at  TIMESTAMP
docker_finished_at TIMESTAMP
output           TEXT - Job logs
feedback         JSONB - Structured results
container_id     VARCHAR
```

**Job Types:**
- `package` - Package project for offline use
- `delta_apply` - Apply field edits to data sources
- `process_projectfile` - Parse QGIS project file

**Job Statuses:**
- `pending` - Waiting to start
- `queued` - In queue
- `started` - Currently running
- `finished` - Completed successfully
- `failed` - Error occurred

---

#### 7. **core_projectcollaborator** - Project Permissions
Manages who can access/edit projects.

**Key Columns:**
```sql
id              INTEGER PRIMARY KEY
project_id      UUID
collaborator_id INTEGER - Links to core_user
role            VARCHAR(20) - admin/manager/editor/reporter/reader
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

**Roles:**
- `admin` - Full control
- `manager` - Can manage settings
- `editor` - Can edit data
- `reporter` - Can add data, not edit
- `reader` - View only

---

#### 8. **core_organization** - Organizations
Company/group accounts.

**Key Columns:**
```sql
user_ptr_id              INTEGER PRIMARY KEY (links to core_user)
organization_owner_id    INTEGER
is_organization_public   BOOLEAN
created_at               TIMESTAMP
updated_at               TIMESTAMP
```

---

#### 9. **core_organizationmember** - Organization Membership

**Key Columns:**
```sql
id                      INTEGER PRIMARY KEY
organization_id         INTEGER
member_id               INTEGER - Links to core_user (PERSON type)
role                    VARCHAR(20)
is_public               BOOLEAN
created_at              TIMESTAMP
```

---

#### 10. **core_geodb** - User Geodatabase Connections
Per-user PostGIS database for storing project data.

**Key Columns:**
```sql
user_id    INTEGER PRIMARY KEY
username   VARCHAR(255)
dbname     VARCHAR(255)
hostname   VARCHAR(255)
port       INTEGER
created_at TIMESTAMP
```

---

### Supporting Tables

**Authentication & Access:**
- `authentication_authtoken` - API tokens
- `account_emailaddress` - User email addresses
- `axes_accessattempt` - Failed login tracking

**Jobs & Background Tasks:**
- `core_packagejob` - Packaging jobs
- `core_applyjob` - Delta application jobs
- `core_applyjobdelta` - Links deltas to apply jobs
- `core_processprojectfilejob` - QGIS file processing

**Audit & Logging:**
- `auditlog_logentry` - Audit trail
- `django_admin_log` - Admin actions

**System Tables:**
- `django_migrations` - Schema version tracking
- `django_session` - User sessions
- `django_content_type` - Model registry

---

## Data Flow: From Field to Database

### 1. Project Creation
```
User creates project in web UI
    ↓
core_project record created
    ↓
User uploads QGIS project file (.qgs/.qgz)
    ↓
filestorage_file + filestorage_fileversion created
    ↓
core_processprojectfilejob triggered
    ↓
Job parses .qgs file
    ↓
project_details JSONB populated with layer metadata
```

### 2. Mobile Field Work
```
QField app syncs project to mobile device
    ↓
User edits features, takes photos
    ↓
Changes stored as deltas locally
    ↓
User syncs back to server
    ↓
core_delta records created
    ↓
Triggers extract new_geom/old_geom from content
    ↓
core_applyjob created to apply deltas
    ↓
Job updates underlying data sources
    ↓
Map view reflects changes
```

### 3. File Uploads (Photos, Documents)
```
User attaches photo to feature in QField
    ↓
Photo uploaded via API
    ↓
filestorage_file record created (file_type=1)
    ↓
File saved to MinIO/S3 storage
    ↓
filestorage_fileversion with S3 path
    ↓
File linked to project
```

---

## Key Queries for Troubleshooting

### Check Project Health
```sql
SELECT
    p.id,
    p.name,
    p.the_qgis_file_name,
    CASE WHEN p.project_details IS NULL THEN 'NO LAYERS' ELSE 'HAS LAYERS' END as status,
    p.data_last_updated_at,
    COUNT(DISTINCT f.id) as file_count,
    COUNT(DISTINCT d.id) as delta_count
FROM core_project p
LEFT JOIN filestorage_file f ON f.project_id = p.id
LEFT JOIN core_delta d ON d.project_id = p.id
GROUP BY p.id, p.name, p.the_qgis_file_name, p.project_details, p.data_last_updated_at
ORDER BY p.updated_at DESC;
```

### Check Failed Deltas
```sql
SELECT
    d.id,
    d.project_id,
    p.name as project_name,
    d.last_status,
    d.last_feedback,
    d.created_at,
    u.username as created_by
FROM core_delta d
JOIN core_project p ON d.project_id = p.id
JOIN core_user u ON d.created_by_id = u.id
WHERE d.last_status IN ('conflict', 'error', 'unpermitted')
ORDER BY d.created_at DESC;
```

### Check Failed Jobs
```sql
SELECT
    j.id,
    j.type,
    j.status,
    p.name as project_name,
    j.created_at,
    j.finished_at,
    LEFT(j.output, 500) as error_preview
FROM core_job j
JOIN core_project p ON j.project_id = p.id
WHERE j.status = 'failed'
ORDER BY j.created_at DESC
LIMIT 20;
```

### Check Recent Activity
```sql
SELECT
    'Delta' as type,
    d.created_at as timestamp,
    p.name as project_name,
    u.username,
    d.last_status as status
FROM core_delta d
JOIN core_project p ON d.project_id = p.id
JOIN core_user u ON d.created_by_id = u.id
UNION ALL
SELECT
    'File Upload' as type,
    f.uploaded_at as timestamp,
    p.name as project_name,
    u.username,
    f.name as status
FROM filestorage_file f
JOIN core_project p ON f.project_id = p.id
LEFT JOIN core_user u ON f.uploaded_by_id = u.id
ORDER BY timestamp DESC
LIMIT 50;
```

### Find Missing Layer Configurations
```sql
-- Projects without layer details (won't display in map)
SELECT id, name, created_at, updated_at
FROM core_project
WHERE project_details IS NULL
ORDER BY updated_at DESC;
```

### Check Geometry Data
```sql
-- Verify deltas have valid geometries
SELECT
    COUNT(*) as total_deltas,
    COUNT(new_geom) as has_new_geom,
    COUNT(old_geom) as has_old_geom,
    COUNT(*) - COUNT(new_geom) as missing_geom
FROM core_delta
WHERE project_id = 'PROJECT-UUID-HERE';
```

---

## Access for Team Members (e.g., Hein)

### Read-Only Access (Recommended)
```sql
-- Create read-only user
CREATE USER hein_readonly WITH PASSWORD 'secure_password_here';
GRANT CONNECT ON DATABASE qfieldcloud_db TO hein_readonly;
GRANT USAGE ON SCHEMA public TO hein_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO hein_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO hein_readonly;
```

### Connection String for External Access
```
postgresql://hein_readonly:PASSWORD@srv1083126.hstgr.cloud:5433/qfieldcloud_db
```

**Firewall Note:** Port 5433 must be open for external connections. Verify with:
```bash
telnet srv1083126.hstgr.cloud 5433
```

---

## Storage Configuration

### MinIO (S3-Compatible Object Storage)
- **Console:** http://srv1083126.hstgr.cloud:8010
- **API:** http://172.17.0.1:8009
- **Bucket:** qfieldcloud-prod
- **User:** minioadmin
- **Password:** See .env file

All uploaded files (photos, documents, project files) are stored in MinIO.

---

## Backup Recommendations

### Daily Automated Backup
```bash
#!/bin/bash
# Add to crontab: 0 2 * * * /root/backup-qfield-db.sh

BACKUP_DIR="/backup/qfieldcloud"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/qfieldcloud_db_$DATE.sql.gz"

mkdir -p $BACKUP_DIR

# Backup database
docker exec qfieldcloud-db-1 pg_dump -U qfieldcloud_db_admin qfieldcloud_db | gzip > $BACKUP_FILE

# Keep last 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_FILE"
```

### Manual Backup
```bash
docker exec qfieldcloud-db-1 pg_dump -U qfieldcloud_db_admin qfieldcloud_db > qfield_backup_$(date +%Y%m%d).sql
```

### Restore from Backup
```bash
cat backup.sql | docker exec -i qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db
```

---

## Notes

- Production database is on the VPS (NOT Neon cloud)
- Local development uses separate Neon database
- All table names use lowercase with underscores
- UUIDs are used for projects, deltas, jobs
- Integer IDs for users, files
- Geometry data uses SRID 4326 (WGS84)
- All timestamps are UTC with timezone

---

**Document Version:** 1.0
**Created:** 2025-11-18
**Maintained By:** VelocityFibre DevOps
