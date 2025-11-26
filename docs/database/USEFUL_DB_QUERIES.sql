-- ============================================================================
-- QFIELDCLOUD DATABASE USEFUL QUERIES
-- ============================================================================
-- Collection of ready-to-use SQL queries for debugging and inspecting
-- QFieldCloud projects, files, deltas, and map display issues.
--
-- Usage:
--   1. SSH into VPS: ssh -i ~/.ssh/qfield_vps root@72.61.166.168
--   2. Enter PostgreSQL: docker exec -it qfieldcloud-db-1 psql -U qfieldcloud_db_admin -d qfieldcloud_db
--   3. Copy and run queries below (replace 'YOUR-PROJECT-UUID' with actual ID)
-- ============================================================================

-- ============================================================================
-- SECTION 1: PROJECT OVERVIEW & DISCOVERY
-- ============================================================================

-- 1.1 List all projects with basic info
SELECT
    p.id,
    p.name,
    u.username as owner,
    p.the_qgis_file_name,
    p.is_public,
    p.created_at,
    p.data_last_updated_at
FROM core_project p
JOIN core_user u ON p.owner_id = u.id
ORDER BY p.created_at DESC
LIMIT 20;

-- 1.2 Search projects by name
SELECT
    p.id,
    p.name,
    u.username as owner,
    p.created_at
FROM core_project p
JOIN core_user u ON p.owner_id = u.id
WHERE p.name ILIKE '%search-term%'
ORDER BY p.created_at DESC;

-- 1.3 Get complete overview for a specific project
SELECT
    p.id as project_id,
    p.name as project_name,
    u.username as owner,
    u.email as owner_email,
    p.the_qgis_file_name,
    p.is_public,
    p.created_at,
    p.updated_at,
    p.data_last_updated_at,
    p.data_last_packaged_at,
    p.file_storage_bytes,
    (SELECT COUNT(*) FROM filestorage_file WHERE project_id = p.id) as file_count,
    (SELECT COUNT(*) FROM core_delta WHERE project_id = p.id) as total_deltas,
    (SELECT COUNT(*) FROM core_delta WHERE project_id = p.id AND last_status = 'pending') as pending_deltas,
    (SELECT COUNT(*) FROM core_projectcollaborator WHERE project_id = p.id) as collaborator_count,
    p.project_details->>'crs' as crs,
    p.project_details->>'extent' as extent
FROM core_project p
JOIN core_user u ON p.owner_id = u.id
WHERE p.id = 'YOUR-PROJECT-UUID';

-- 1.4 Get projects by owner username
SELECT
    p.id,
    p.name,
    p.created_at,
    p.is_public
FROM core_project p
JOIN core_user u ON p.owner_id = u.id
WHERE u.username = 'username-here'
ORDER BY p.created_at DESC;


-- ============================================================================
-- SECTION 2: PROJECT LAYER INSPECTION (CRITICAL FOR MAP DISPLAY)
-- ============================================================================

-- 2.1 List all layers in a project with validation status
SELECT
    p.name as project_name,
    jsonb_object_keys(p.project_details->'layers_by_id') as layer_id,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' as layer_name,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'type_name' as layer_type,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'wkb_type' as geometry_type,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'crs' as crs,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'is_valid' as is_valid,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'error_code' as error_code,
    regexp_replace(
        p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'filename',
        '^.*/files/', ''
    ) as filename
FROM core_project p
WHERE p.id = 'YOUR-PROJECT-UUID';

-- 2.2 Find INVALID layers in a project
SELECT
    p.name as project,
    jsonb_object_keys(p.project_details->'layers_by_id') as layer_id,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' as layer_name,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'error_code' as error_code,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'error_message' as error_message,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'error_summary' as error_summary
FROM core_project p
WHERE p.id = 'YOUR-PROJECT-UUID'
  AND p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'is_valid' = 'false';

-- 2.3 Get detailed layer configuration (full JSON)
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    jsonb_pretty(
        project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')
    ) as layer_config
FROM core_project
WHERE id = 'YOUR-PROJECT-UUID';

-- 2.4 Extract project CRS and extent
SELECT
    name as project_name,
    project_details->>'crs' as crs,
    project_details->>'extent' as extent_wkt,
    -- Parse extent as PostGIS geometry for spatial queries
    ST_AsText(ST_GeomFromText(project_details->>'extent', 4326)) as extent_geometry
FROM core_project
WHERE id = 'YOUR-PROJECT-UUID';


-- ============================================================================
-- SECTION 3: FILE STORAGE INSPECTION
-- ============================================================================

-- 3.1 List all files for a project
SELECT
    f.id,
    f.name,
    CASE f.file_type
        WHEN 1 THEN 'Project File'
        WHEN 2 THEN 'Package/Export'
        ELSE 'Unknown'
    END as file_type,
    fv.size,
    pg_size_pretty(fv.size) as size_human,
    fv.content as storage_path,
    fv.file_storage,
    f.uploaded_at,
    u.username as uploaded_by,
    f.latest_version_count as version_count
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
LEFT JOIN core_user u ON f.uploaded_by_id = u.id
WHERE f.project_id = 'YOUR-PROJECT-UUID'
ORDER BY f.name;

-- 3.2 Verify layer files exist in storage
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
    WHERE p.id = 'YOUR-PROJECT-UUID'
)
SELECT
    lf.layer_name,
    lf.expected_filename,
    f.id as file_id,
    f.name as actual_filename,
    CASE
        WHEN f.id IS NULL THEN '❌ MISSING'
        ELSE '✓ EXISTS'
    END as file_status,
    fv.size,
    pg_size_pretty(fv.size) as size_human
FROM layer_files lf
LEFT JOIN filestorage_file f ON lf.project_id = f.project_id AND lf.expected_filename = f.name
LEFT JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id;

-- 3.3 Get file version history
SELECT
    f.name,
    fv.id as version_id,
    fv.size,
    pg_size_pretty(fv.size) as size_human,
    fv.uploaded_at,
    u.username as uploaded_by,
    fv.content as storage_path,
    encode(fv.md5sum, 'hex') as md5,
    encode(fv.sha256sum, 'hex') as sha256
FROM filestorage_file f
JOIN filestorage_fileversion fv ON fv.file_id = f.id
LEFT JOIN core_user u ON fv.uploaded_by_id = u.id
WHERE f.project_id = 'YOUR-PROJECT-UUID'
  AND f.name = 'filename.gpkg'
ORDER BY fv.uploaded_at DESC;

-- 3.4 Find large files in a project
SELECT
    f.name,
    fv.size as bytes,
    pg_size_pretty(fv.size) as size,
    CASE f.file_type
        WHEN 1 THEN 'Project File'
        WHEN 2 THEN 'Package'
    END as type,
    fv.uploaded_at
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = 'YOUR-PROJECT-UUID'
ORDER BY fv.size DESC;


-- ============================================================================
-- SECTION 4: DELTA (DATA CHANGES) INSPECTION
-- ============================================================================

-- 4.1 Recent deltas for a project
SELECT
    d.id,
    d.created_at,
    u.username as created_by,
    d.last_status,
    d.content->>'method' as method,
    d.content->>'localLayerName' as layer_name,
    d.content->>'localPk' as feature_pk,
    d.last_apply_attempt_at,
    ST_AsText(d.new_geom) as new_geometry,
    ST_AsText(d.old_geom) as old_geometry
FROM core_delta d
JOIN core_user u ON d.created_by_id = u.id
WHERE d.project_id = 'YOUR-PROJECT-UUID'
ORDER BY d.created_at DESC
LIMIT 20;

-- 4.2 Count deltas by status
SELECT
    last_status,
    COUNT(*) as count
FROM core_delta
WHERE project_id = 'YOUR-PROJECT-UUID'
GROUP BY last_status
ORDER BY count DESC;

-- 4.3 Find pending/unapplied deltas
SELECT
    d.id,
    d.created_at,
    u.username,
    d.content->>'localLayerName' as layer,
    d.content->>'method' as method,
    d.content->>'localPk' as feature_pk,
    d.last_status
FROM core_delta d
JOIN core_user u ON d.created_by_id = u.id
WHERE d.project_id = 'YOUR-PROJECT-UUID'
  AND d.last_status IN ('pending', 'error', 'conflict')
ORDER BY d.created_at DESC;

-- 4.4 Delta details with attribute changes
SELECT
    d.id,
    d.created_at,
    u.username,
    d.content->>'localLayerName' as layer_name,
    d.content->>'method' as method,
    d.content->'old'->'attributes' as old_attributes,
    d.content->'new'->'attributes' as new_attributes,
    jsonb_pretty(d.content) as full_delta_content
FROM core_delta d
JOIN core_user u ON d.created_by_id = u.id
WHERE d.project_id = 'YOUR-PROJECT-UUID'
  AND d.id = 'DELTA-UUID';

-- 4.5 Deltas by layer
SELECT
    d.content->>'localLayerName' as layer_name,
    COUNT(*) as delta_count,
    COUNT(*) FILTER (WHERE d.last_status = 'applied') as applied,
    COUNT(*) FILTER (WHERE d.last_status = 'pending') as pending,
    COUNT(*) FILTER (WHERE d.last_status = 'error') as errors,
    MIN(d.created_at) as first_delta,
    MAX(d.created_at) as last_delta
FROM core_delta d
WHERE d.project_id = 'YOUR-PROJECT-UUID'
GROUP BY d.content->>'localLayerName'
ORDER BY delta_count DESC;

-- 4.6 Deltas by user
SELECT
    u.username,
    COUNT(*) as total_deltas,
    COUNT(*) FILTER (WHERE d.last_status = 'applied') as applied,
    COUNT(*) FILTER (WHERE d.last_status = 'pending') as pending,
    MIN(d.created_at) as first_edit,
    MAX(d.created_at) as last_edit
FROM core_delta d
JOIN core_user u ON d.created_by_id = u.id
WHERE d.project_id = 'YOUR-PROJECT-UUID'
GROUP BY u.username
ORDER BY total_deltas DESC;


-- ============================================================================
-- SECTION 5: JOB PROCESSING & PACKAGING
-- ============================================================================

-- 5.1 Recent jobs for a project
SELECT
    j.id,
    j.type,
    j.status,
    j.created_at,
    j.started_at,
    j.finished_at,
    EXTRACT(EPOCH FROM (j.finished_at - j.started_at)) as duration_seconds,
    u.username as created_by
FROM core_job j
JOIN core_user u ON j.created_by_id = u.id
WHERE j.project_id = 'YOUR-PROJECT-UUID'
ORDER BY j.created_at DESC
LIMIT 20;

-- 5.2 Failed jobs with error output
SELECT
    j.id,
    j.type,
    j.status,
    j.created_at,
    j.finished_at,
    j.output as error_output,
    jsonb_pretty(j.feedback) as feedback
FROM core_job j
WHERE j.project_id = 'YOUR-PROJECT-UUID'
  AND j.status = 'failed'
ORDER BY j.created_at DESC;

-- 5.3 Package job status
SELECT
    j.id,
    j.status,
    j.created_at,
    j.started_at,
    j.finished_at,
    CASE
        WHEN j.finished_at IS NOT NULL THEN
            EXTRACT(EPOCH FROM (j.finished_at - j.started_at)) || ' seconds'
        ELSE 'Still running'
    END as duration,
    j.output
FROM core_job j
JOIN core_packagejob pj ON j.id = pj.job_ptr_id
WHERE j.project_id = 'YOUR-PROJECT-UUID'
ORDER BY j.created_at DESC
LIMIT 5;

-- 5.4 Apply delta job details
SELECT
    j.id as job_id,
    j.status,
    j.created_at,
    j.finished_at,
    d.id as delta_id,
    d.last_status as delta_status,
    d.content->>'localLayerName' as layer_name,
    u.username as user
FROM core_job j
JOIN core_applyjob aj ON j.id = aj.job_ptr_id
JOIN core_applyjobdelta ajd ON aj.job_ptr_id = ajd.applyjob_id
JOIN core_delta d ON ajd.delta_id = d.id
JOIN core_user u ON d.created_by_id = u.id
WHERE j.project_id = 'YOUR-PROJECT-UUID'
ORDER BY j.created_at DESC
LIMIT 20;

-- 5.5 Current running jobs
SELECT
    j.id,
    j.type,
    j.status,
    p.name as project_name,
    j.created_at,
    j.started_at,
    EXTRACT(EPOCH FROM (NOW() - j.started_at)) as running_seconds,
    j.container_id
FROM core_job j
JOIN core_project p ON j.project_id = p.id
WHERE j.status IN ('pending', 'started')
ORDER BY j.created_at DESC;


-- ============================================================================
-- SECTION 6: USER & COLLABORATION
-- ============================================================================

-- 6.1 Project collaborators with roles
SELECT
    u.username,
    u.email,
    pc.role,
    pc.created_at as added_at,
    creator.username as added_by,
    pc.is_incognito
FROM core_projectcollaborator pc
JOIN core_user u ON pc.collaborator_id = u.id
LEFT JOIN core_user creator ON pc.created_by_id = creator.id
WHERE pc.project_id = 'YOUR-PROJECT-UUID'
ORDER BY pc.created_at;

-- 6.2 All projects a user can access (owned or collaborated)
SELECT DISTINCT
    p.id,
    p.name,
    CASE
        WHEN p.owner_id = 123 THEN 'Owner'
        ELSE pc.role
    END as access_level,
    p.is_public,
    p.updated_at
FROM core_project p
LEFT JOIN core_projectcollaborator pc ON p.id = pc.project_id
WHERE p.owner_id = 123  -- Replace with user ID
   OR pc.collaborator_id = 123
ORDER BY p.updated_at DESC;

-- 6.3 Get user ID from username
SELECT id, username, email, type, is_active
FROM core_user
WHERE username = 'username-here';


-- ============================================================================
-- SECTION 7: DIAGNOSTIC QUERIES FOR MAP DISPLAY ISSUES
-- ============================================================================

-- 7.1 Complete map display diagnostic for a project
WITH project_info AS (
    SELECT
        id,
        name,
        the_qgis_file_name,
        project_details->>'crs' as project_crs,
        project_details->>'extent' as project_extent,
        (project_details->'layers_by_id') IS NOT NULL as has_layers
    FROM core_project
    WHERE id = 'YOUR-PROJECT-UUID'
),
layer_summary AS (
    SELECT
        COUNT(*) as total_layers,
        COUNT(*) FILTER (WHERE
            p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'is_valid' = 'true'
        ) as valid_layers,
        COUNT(*) FILTER (WHERE
            p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'is_valid' = 'false'
        ) as invalid_layers
    FROM core_project p, jsonb_object_keys(p.project_details->'layers_by_id')
    WHERE p.id = 'YOUR-PROJECT-UUID'
),
file_summary AS (
    SELECT
        COUNT(*) as total_files,
        SUM(fv.size) as total_size,
        pg_size_pretty(SUM(fv.size)) as total_size_human
    FROM filestorage_file f
    JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
    WHERE f.project_id = 'YOUR-PROJECT-UUID'
)
SELECT
    pi.*,
    ls.*,
    fs.*
FROM project_info pi, layer_summary ls, file_summary fs;

-- 7.2 Check if layer filenames match actual files
WITH layer_files AS (
    SELECT
        jsonb_object_keys(project_details->'layers_by_id') as layer_id,
        project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer_name,
        regexp_replace(
            project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'filename',
            '^.*/files/', ''
        ) as expected_filename
    FROM core_project
    WHERE id = 'YOUR-PROJECT-UUID'
)
SELECT
    lf.layer_name,
    lf.expected_filename,
    f.name as actual_filename,
    CASE
        WHEN f.name IS NULL THEN '❌ FILE MISSING - Layer will not display'
        WHEN f.name != lf.expected_filename THEN '⚠️  FILENAME MISMATCH'
        ELSE '✓ OK'
    END as status
FROM layer_files lf
LEFT JOIN filestorage_file f ON f.project_id = 'YOUR-PROJECT-UUID' AND f.name = lf.expected_filename;

-- 7.3 Validate CRS consistency
SELECT
    project_details->>'crs' as project_crs,
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer_name,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'crs' as layer_crs,
    CASE
        WHEN project_details->>'crs' != project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'crs'
        THEN '⚠️  CRS MISMATCH - May cause display issues'
        ELSE '✓ OK'
    END as crs_status
FROM core_project
WHERE id = 'YOUR-PROJECT-UUID';


-- ============================================================================
-- SECTION 8: SPATIAL QUERIES (PostGIS)
-- ============================================================================

-- 8.1 Find deltas within a geographic area (bounding box)
SELECT
    d.id,
    d.created_at,
    u.username,
    d.content->>'localLayerName' as layer,
    ST_AsText(d.new_geom) as geometry,
    ST_Y(d.new_geom) as latitude,
    ST_X(d.new_geom) as longitude
FROM core_delta d
JOIN core_user u ON d.created_by_id = u.id
WHERE d.project_id = 'YOUR-PROJECT-UUID'
  AND d.new_geom && ST_MakeEnvelope(
      18.98,  -- min longitude
      -34.16, -- min latitude
      18.99,  -- max longitude
      -34.15, -- max latitude
      4326
  )
ORDER BY d.created_at DESC;

-- 8.2 Find deltas within distance of a point
SELECT
    d.id,
    d.created_at,
    u.username,
    d.content->>'localLayerName' as layer,
    ST_AsText(d.new_geom) as geometry,
    ST_Distance(
        d.new_geom::geography,
        ST_SetSRID(ST_MakePoint(18.988, -34.157), 4326)::geography
    ) as distance_meters
FROM core_delta d
JOIN core_user u ON d.created_by_id = u.id
WHERE d.project_id = 'YOUR-PROJECT-UUID'
  AND ST_DWithin(
      d.new_geom::geography,
      ST_SetSRID(ST_MakePoint(18.988, -34.157), 4326)::geography,
      1000  -- 1000 meters = 1km
  )
ORDER BY distance_meters;

-- 8.3 Calculate project extent from actual delta geometries
SELECT
    ST_Extent(new_geom) as geometries_extent,
    ST_AsText(ST_Extent(new_geom)) as extent_wkt,
    ST_XMin(ST_Extent(new_geom)) as min_longitude,
    ST_YMin(ST_Extent(new_geom)) as min_latitude,
    ST_XMax(ST_Extent(new_geom)) as max_longitude,
    ST_YMax(ST_Extent(new_geom)) as max_latitude
FROM core_delta
WHERE project_id = 'YOUR-PROJECT-UUID'
  AND new_geom IS NOT NULL;


-- ============================================================================
-- SECTION 9: MAINTENANCE & CLEANUP
-- ============================================================================

-- 9.1 Find old deltas (applied more than 30 days ago)
SELECT
    COUNT(*) as old_delta_count,
    SUM(pg_column_size(content)) as content_size_bytes,
    pg_size_pretty(SUM(pg_column_size(content))) as content_size_human
FROM core_delta
WHERE project_id = 'YOUR-PROJECT-UUID'
  AND last_status = 'applied'
  AND last_apply_attempt_at < NOW() - INTERVAL '30 days';

-- 9.2 Storage usage breakdown by project
SELECT
    p.name as project_name,
    p.file_storage_bytes,
    pg_size_pretty(p.file_storage_bytes) as storage_human,
    COUNT(f.id) as file_count,
    SUM(fv.size) as actual_file_size,
    pg_size_pretty(SUM(fv.size)) as actual_size_human
FROM core_project p
LEFT JOIN filestorage_file f ON p.id = f.project_id
LEFT JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE p.id = 'YOUR-PROJECT-UUID'
GROUP BY p.id, p.name, p.file_storage_bytes;

-- 9.3 Find duplicate files (same checksum)
SELECT
    encode(fv.md5sum, 'hex') as md5,
    COUNT(*) as file_count,
    array_agg(f.name) as filenames,
    SUM(fv.size) as total_size,
    pg_size_pretty(SUM(fv.size)) as size_human
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = 'YOUR-PROJECT-UUID'
GROUP BY fv.md5sum
HAVING COUNT(*) > 1;


-- ============================================================================
-- SECTION 10: ADMINISTRATIVE QUERIES
-- ============================================================================

-- 10.1 Database size overview
SELECT
    pg_size_pretty(pg_database_size('qfieldcloud_db')) as database_size;

-- 10.2 Table sizes
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
    pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) as table_size,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename) - pg_relation_size(schemaname||'.'||tablename)) as index_size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 20;

-- 10.3 Count records in main tables
SELECT
    (SELECT COUNT(*) FROM core_project) as projects,
    (SELECT COUNT(*) FROM core_user) as users,
    (SELECT COUNT(*) FROM filestorage_file) as files,
    (SELECT COUNT(*) FROM core_delta) as deltas,
    (SELECT COUNT(*) FROM core_job) as jobs;

-- 10.4 Active users (made changes in last 30 days)
SELECT
    u.username,
    u.email,
    COUNT(DISTINCT d.project_id) as projects_edited,
    COUNT(d.id) as total_deltas,
    MAX(d.created_at) as last_edit
FROM core_user u
JOIN core_delta d ON u.id = d.created_by_id
WHERE d.created_at > NOW() - INTERVAL '30 days'
GROUP BY u.id, u.username, u.email
ORDER BY total_deltas DESC;


-- ============================================================================
-- SECTION 11: UPDATE QUERIES (USE WITH CAUTION!)
-- ============================================================================

-- 11.1 Update project extent (if incorrect)
-- CAUTION: Test extent coordinates first!
UPDATE core_project
SET project_details = jsonb_set(
    project_details,
    '{extent}',
    '"Polygon ((min_lon min_lat, max_lon min_lat, max_lon max_lat, min_lon max_lat, min_lon min_lat))"'
)
WHERE id = 'YOUR-PROJECT-UUID';

-- 11.2 Update project CRS
-- CAUTION: Ensure all layers use the same CRS!
UPDATE core_project
SET project_details = jsonb_set(
    project_details,
    '{crs}',
    '"EPSG:4326"'
)
WHERE id = 'YOUR-PROJECT-UUID';

-- 11.3 Mark invalid layer as valid (if manually fixed)
-- CAUTION: Only do this if you've verified the layer is actually valid!
-- This is a complex update - contact admin for help

-- 11.4 Retry failed deltas (change status back to pending)
-- CAUTION: Only if you've fixed the underlying issue!
UPDATE core_delta
SET last_status = 'pending',
    last_apply_attempt_at = NULL
WHERE project_id = 'YOUR-PROJECT-UUID'
  AND last_status = 'error'
  AND id = 'SPECIFIC-DELTA-UUID';


-- ============================================================================
-- USAGE EXAMPLES WITH REAL PROJECT
-- ============================================================================

-- Example: Full diagnostic for project "VF_FT_Civil_Optical_Master_18-14-25"

-- Step 1: Get project UUID
SELECT id, name FROM core_project WHERE name LIKE '%VF_FT_Civil%';
-- Result: 4db63ce5-e188-4887-95a7-52bd4b53df67

-- Step 2: Check layers
SELECT
    jsonb_object_keys(project_details->'layers_by_id') as layer_id,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'name' as layer_name,
    project_details->'layers_by_id'->jsonb_object_keys(project_details->'layers_by_id')->>'is_valid' as valid
FROM core_project
WHERE id = '4db63ce5-e188-4887-95a7-52bd4b53df67';

-- Step 3: Verify files exist
SELECT name, pg_size_pretty(size)
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
WHERE f.project_id = '4db63ce5-e188-4887-95a7-52bd4b53df67';

-- Step 4: Check for recent deltas
SELECT created_at, last_status, content->>'localLayerName' as layer
FROM core_delta
WHERE project_id = '4db63ce5-e188-4887-95a7-52bd4b53df67'
ORDER BY created_at DESC
LIMIT 10;

-- ============================================================================
-- END OF USEFUL QUERIES
-- ============================================================================
