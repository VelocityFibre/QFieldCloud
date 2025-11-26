# OES Sync Automation

Automated system to match OES reports with Home Connections from QFieldCloud projects.

## Overview

This automation:
1. Extracts all Home Connection data from QFieldCloud projects (with coordinates)
2. Matches them against daily OES reports
3. Outputs a CSV with matched connections: Drop Number, Latitude, Longitude

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         OES SYNC WORKFLOW                            │
└─────────────────────────────────────────────────────────────────────┘

1. QFieldCloud Projects (Production VPS: 72.61.166.168)
   ↓
   - Multiple projects with Home Connection layers
   - Stored in GeoPackage files (.gpkg)
   - Database: qfieldcloud_db (PostgreSQL + PostGIS)

2. Extract Home Connections (extract_home_connections.py)
   ↓
   - Queries database for all projects
   - Finds Home Connection layers
   - Reads GeoPackage files
   - Extracts: Drop Number (from "Label" field), Latitude, Longitude
   - Combines all into: data/home_connections/home_connections_all.csv

3. OES Report (Daily from Fibertime)
   ↓
   - Place in: data/oes_reports/oes_report_latest.csv (or .xlsx)
   - Contains: Drop Number + other OES data

4. Match Connections (match_oes_connections.py)
   ↓
   - Reads Home Connections CSV
   - Reads OES Report
   - Matches on: Drop Number
   - Outputs: data/matched_connections/matched_connections_YYYY-MM-DD.csv

5. Output CSV
   ↓
   - Columns: Drop Number, Latitude, Longitude
   - Only connections that appear in BOTH datasets
   - Ready for next automation step
```

## Directory Structure

```
/home/louisdup/VF/vps/hostinger/qfield/
├── scripts/
│   ├── extract_home_connections.py   # Step 1: Extract from QFieldCloud
│   ├── match_oes_connections.py      # Step 2: Match with OES report
│   ├── run_oes_sync.sh               # Main runner (runs both steps)
│   └── deploy_to_vps.sh              # Deploy scripts to production VPS
├── data/
│   ├── oes_reports/                  # Place daily OES reports here
│   │   └── oes_report_latest.csv     # Current OES report
│   ├── home_connections/             # Extracted home connections
│   │   └── home_connections_all.csv  # Combined from all projects
│   └── matched_connections/          # Final matched output
│       ├── matched_connections_latest.csv
│       └── matched_connections_YYYY-MM-DD_HHMMSS.csv
└── docs/
    └── VELOCITY OES REPORT 20 NOV 2025.xlsx  # Sample OES report
```

## Setup & Installation

### Prerequisites

- Python 3.7+
- PostgreSQL client (psycopg2)
- GeoPandas (for GeoPackage reading)
- Pandas
- Access to QFieldCloud production VPS (72.61.166.168)

### Install Python Dependencies

```bash
# On VPS (where scripts will run)
pip3 install psycopg2-binary geopandas pandas openpyxl
```

### Deployment Options

#### Option 1: Run on VPS (Recommended)

The scripts need access to GeoPackage files stored in Docker volumes on the VPS.

```bash
# From local machine, deploy to VPS
cd /home/louisdup/VF/vps/hostinger/qfield/scripts
./deploy_to_vps.sh

# SSH to VPS
ssh root@72.61.166.168

# Run automation
cd /root/oes_sync/scripts
./run_oes_sync.sh
```

#### Option 2: Run Locally (with SSH file access)

Not recommended - requires copying large GeoPackage files over SSH.

## Usage

### Daily Workflow

1. **Receive OES Report from Fibertime**
   - File format: CSV or Excel (.xlsx)
   - Must contain column: "Drop Number"
   - Save as: `data/oes_reports/oes_report_latest.csv`

2. **Run Automation**
   ```bash
   cd /root/oes_sync/scripts
   ./run_oes_sync.sh
   ```

3. **Retrieve Output**
   - Location: `data/matched_connections/matched_connections_latest.csv`
   - Columns: Drop Number, Latitude, Longitude
   - Use for next automation step

### Manual Steps (Individual Scripts)

**Step 1: Extract Home Connections**
```bash
python3 extract_home_connections.py
```
- Connects to QFieldCloud database
- Finds all Home Connection layers across all projects
- Extracts Drop Number, Latitude, Longitude
- Output: `data/home_connections/home_connections_all.csv`

**Step 2: Match with OES Report**
```bash
python3 match_oes_connections.py
```
- Reads Home Connections CSV
- Reads OES Report
- Matches on Drop Number
- Output: `data/matched_connections/matched_connections_YYYY-MM-DD.csv`

## Configuration

### Database Connection

Edit `extract_home_connections.py`:
```python
DB_CONFIG = {
    'host': '72.61.166.168',  # Production VPS
    'port': 5433,
    'database': 'qfieldcloud_db',
    'user': 'qfieldcloud_db_admin',
    'password': 'c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753'
}
```

### Storage Path

The scripts automatically detect GeoPackage files at:
```
/var/lib/docker/volumes/qfieldcloud_qfieldcloud-files/_data/projects/
```

Override with environment variable:
```bash
export QFIELD_STORAGE_PATH="/custom/path"
python3 extract_home_connections.py
```

## Matching Logic

### Field Mapping

**OES Report:**
- Column: `Drop Number` (e.g., "DR1751267")

**Home Connections:**
- Column: `Label` → Renamed to `Drop Number` in output
- Note: In QFieldCloud HLDs, standardize this field to match OES format

### Match Process

1. Both datasets are cleaned (whitespace removed, converted to strings)
2. Inner join on `Drop Number`
3. Only matched connections are included in output
4. Duplicates are removed (first occurrence kept)

## Output Format

**File:** `matched_connections_YYYY-MM-DD_HHMMSS.csv`

**Columns:**
- `Drop Number` - The connection identifier (e.g., "DR1751267")
- `Latitude` - Decimal degrees (e.g., -34.157)
- `Longitude` - Decimal degrees (e.g., 18.988)

**Sample:**
```
Drop Number,Latitude,Longitude
DR1751267,-34.1234567,18.9876543
DR1853401,-34.2345678,18.8765432
DR470179,-34.3456789,18.7654321
```

## Troubleshooting

### No Home Connections Found

**Problem:** `extract_home_connections.py` finds no Home Connection layers

**Solution:**
- Check that projects have layers with "Home" or "Connection" in the name
- Verify database connection
- Check layer names in QFieldCloud project details

### GeoPackage File Not Found

**Problem:** `File not found: /var/lib/docker/volumes/.../file.gpkg`

**Solution:**
- Ensure script is running on the VPS (not locally)
- Check Docker volumes: `docker volume ls`
- Verify storage path: `ls /var/lib/docker/volumes/qfieldcloud_qfieldcloud-files/_data/`

### No Drop Number Field

**Problem:** `No Drop Number field found in GeoPackage`

**Solution:**
- In QGIS, rename the "Label" field to "Drop Number" in all Home Connection layers
- Or update the field mapping in `extract_home_connections.py`

### No Matches Found

**Problem:** `match_oes_connections.py` produces 0 matches

**Solution:**
- Check Drop Number format in both files
- Ensure no leading/trailing spaces
- Verify both files have valid Drop Numbers
- Example: OES has "DR1234567", Home has "DR 1234567" (space) → Won't match

### SSH Authentication Failures

**Problem:** `Too many authentication failures`

**Solution:**
```bash
# Use specific SSH key
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Or disable other keys temporarily
ssh -o IdentitiesOnly=yes root@72.61.166.168
```

## Database Schema Reference

### Key Tables

**core_project**
- `id` (UUID) - Project ID
- `name` (VARCHAR) - Project name
- `project_details` (JSONB) - Layer definitions

**filestorage_file**
- `id` (SERIAL) - File ID
- `name` (VARCHAR) - Filename (e.g., "HomeConnectionsLawMoaMam.gpkg")
- `project_id` (UUID) - Links to core_project

**filestorage_fileversion**
- `content` (VARCHAR) - Storage path relative to base
- `file_id` (INTEGER) - Links to filestorage_file

### Query Example

Find Home Connection layers:
```sql
SELECT
    p.name as project,
    jsonb_object_keys(p.project_details->'layers_by_id') as layer_id,
    p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' as layer_name
FROM core_project p
WHERE p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' ILIKE '%home%';
```

## Automation Schedule

### Cron Job (Recommended)

Run daily after receiving OES report:

```bash
# Edit crontab on VPS
crontab -e

# Run every day at 9 AM
0 9 * * * cd /root/oes_sync/scripts && ./run_oes_sync.sh >> /root/oes_sync/logs/sync.log 2>&1
```

### Manual Trigger

```bash
ssh root@72.61.166.168 "cd /root/oes_sync/scripts && ./run_oes_sync.sh"
```

## Monitoring & Logs

### Output Logs

Scripts print detailed progress:
- ✅ Success messages (green checkmark)
- ⚠️  Warnings (yellow triangle)
- ❌ Errors (red X)

### Log Files

Create log directory:
```bash
mkdir -p /root/oes_sync/logs
```

Redirect output:
```bash
./run_oes_sync.sh > logs/sync_$(date +%Y%m%d_%H%M%S).log 2>&1
```

### Statistics

Each run outputs:
- Total connections extracted from QFieldCloud
- Total connections in OES report
- Number of matches
- Number of unmatched (OES-only and Home-only)

## Next Steps

After running this automation, use the output CSV for:
1. Importing matched connections to another system
2. Generating reports
3. Updating customer databases
4. Creating maps/visualizations

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review script output for error messages
3. Check database connectivity
4. Verify file paths and permissions

## Version History

- **v1.0** (2025-11-24): Initial release
  - Extract Home Connections from all QFieldCloud projects
  - Match with OES reports
  - Output matched connections CSV
