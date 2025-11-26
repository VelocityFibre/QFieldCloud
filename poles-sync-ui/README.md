# Poles Sync Module v1.0

Complete poles synchronization module for QFieldCloud - Extracts poles from all "Home" projects and syncs to a destination project.

**Status:** ✅ Ready for Deployment
**Port:** 3001
**Architecture:** Completely separate from OES Sync (port 3000)

---

## 🎯 What It Does

Extracts all ~5,270 poles from "Home" projects in the database:
- **🟢 Planted Poles** (~630) - PolePlant = 'Yes'
- **🔵 Surveyed Poles** (~125) - PolePlant = 'No'
- **⚪ Unknown Status** (~4,500) - PolePlant = NULL

Creates three auto-configured layers with color-coded styling in your chosen QFieldCloud project.

---

## 📁 Project Structure

```
poles-sync-ui/
├── scripts/
│   ├── extract_poles.py         # Extract poles from Home projects
│   ├── consolidate_poles.py     # Merge duplicates (5m GPS tolerance)
│   └── upload_poles.py          # Upload to QFieldCloud
├── public/
│   └── index.html               # Web interface
├── server.js                    # Express web server
├── sync-wrapper.sh              # Pipeline orchestration script
├── ecosystem.config.js          # PM2 configuration
├── package.json                 # Node.js dependencies
├── .env                         # Environment variables
├── poles-sync.service           # systemd service file
└── README.md                    # This file
```

---

## 🚀 Deployment Guide

### Step 1: Install Dependencies

```bash
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui

# Install Node.js dependencies
npm install

# Verify Python3 is available
python3 --version
```

### Step 2: Configure Environment

Environment variables are already configured in `.env`:
- Database: Neon PostgreSQL
- Port: 3001
- Data directory: `./data/`

No changes needed unless you want to modify defaults.

### Step 3: Create Logs Directory

```bash
mkdir -p logs
```

### Step 4: Start with PM2

```bash
# Start the service
pm2 start ecosystem.config.js

# Verify it's running
pm2 list

# View logs
pm2 logs poles-sync
```

### Step 5: Enable Auto-Start on Boot

```bash
# Save PM2 process list
pm2 save

# Generate systemd startup script
pm2 startup systemd

# Or manually install systemd service
sudo cp poles-sync.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable poles-sync
sudo systemctl start poles-sync
```

### Step 6: Verify Deployment

```bash
# Check server is running
curl http://localhost:3001/health

# Check from network
curl http://72.61.166.168:3001/health

# Expected response:
# {"success":true,"service":"poles-sync-ui","version":"1.0.0","port":3001,"timestamp":"..."}
```

---

## 🌐 Usage

### Web Interface

Open in browser:
- **Local:** http://localhost:3001
- **Network:** http://72.61.166.168:3001

**Steps:**
1. Select destination project from dropdown
2. Click "Start Poles Sync"
3. Wait for completion (~30-60 seconds)
4. Three layers will be added to your project

### Command Line (Manual)

Run the complete pipeline manually:

```bash
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui

# Run complete sync
./sync-wrapper.sh <project_id>

# Example
./sync-wrapper.sh 4c2437c4-618e-435f-a125-41171bd5c4f7
```

Or run scripts individually:

```bash
# 1. Extract poles
python3 scripts/extract_poles.py

# 2. Consolidate duplicates
python3 scripts/consolidate_poles.py

# 3. Upload to project
python3 scripts/upload_poles.py <project_id>
```

---

## 📊 Output Layers

After sync completes, three layers are added to the destination project:

### 1. Poles_Planted.geojson (🟢 Green)
- **Count:** ~630 poles
- **Criteria:** PolePlant = 'Yes'
- **Use:** Track planted pole infrastructure

### 2. Poles_Surveyed.geojson (🔵 Blue)
- **Count:** ~125 poles
- **Criteria:** PolePlant = 'No'
- **Use:** Track surveyed locations needing planting

### 3. Poles_Unknown.geojson (⚪ Gray)
- **Count:** ~4,500 poles
- **Criteria:** PolePlant = NULL
- **Use:** See full scope of all poles in database

Each layer includes:
- Original pole properties from Home projects
- GPS coordinates
- Source project information
- Consolidation metadata (duplicate count, merged status)
- Timestamps

---

## 🔧 Configuration

### Merge Distance Tolerance

Default: 5 meters GPS tolerance for duplicate detection

To change, edit `scripts/consolidate_poles.py`:

```python
MERGE_DISTANCE_METERS = 5.0  # Change this value
```

### Port Configuration

Default: 3001

To change, edit `.env`:

```bash
PORT=3001  # Change to desired port
```

### Database Configuration

Already configured for Neon database. To change, edit `.env`:

```bash
DB_HOST=your-host
DB_PORT=5432
DB_NAME=your-database
DB_USER=your-user
DB_PASSWORD=your-password
```

---

## 🛠️ Management Commands

### PM2 Management

```bash
# View status
pm2 list

# View logs
pm2 logs poles-sync

# View error logs only
pm2 logs poles-sync --err

# Restart
pm2 restart poles-sync

# Stop
pm2 stop poles-sync

# Start
pm2 start poles-sync

# Delete (stop and remove)
pm2 delete poles-sync

# Monitor in real-time
pm2 monit
```

### systemd Management

```bash
# Status
sudo systemctl status poles-sync

# Start
sudo systemctl start poles-sync

# Stop
sudo systemctl stop poles-sync

# Restart
sudo systemctl restart poles-sync

# Enable auto-start
sudo systemctl enable poles-sync

# Disable auto-start
sudo systemctl disable poles-sync

# View logs
sudo journalctl -u poles-sync -f
```

---

## 📈 Monitoring

### Check Server Health

```bash
curl http://localhost:3001/health
```

### View Statistics

```bash
curl http://localhost:3001/api/stats
```

### Check Extraction Data

```bash
# View latest extraction summary
cat data/poles_combined_latest.json | python3 -m json.tool

# View raw poles data
cat data/poles_raw_latest.json | python3 -m json.tool
```

### Log Files

```bash
# PM2 logs
tail -f logs/output.log
tail -f logs/error.log

# Combined logs
tail -f logs/combined.log
```

---

## 🔍 Troubleshooting

### Server won't start

```bash
# Check if port 3001 is already in use
sudo netstat -tulpn | grep 3001

# Kill process using port 3001
sudo kill -9 $(sudo lsof -t -i:3001)

# Restart
pm2 restart poles-sync
```

### Database connection errors

```bash
# Test database connection
python3 -c "
import psycopg2
conn = psycopg2.connect(
    host='ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech',
    port=5432,
    database='neondb',
    user='neondb_owner',
    password='npg_ZmS1lhvnx9HW'
)
print('✅ Database connection successful')
conn.close()
"
```

### No poles extracted

```bash
# Verify Home projects exist
python3 -c "
import psycopg2
conn = psycopg2.connect(
    host='ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech',
    port=5432,
    database='neondb',
    user='neondb_owner',
    password='npg_ZmS1lhvnx9HW'
)
cur = conn.cursor()
cur.execute(\"SELECT COUNT(*) FROM core_project WHERE name ILIKE '%Home%'\")
print(f'Home projects found: {cur.fetchone()[0]}')
conn.close()
"
```

### Sync fails during upload

```bash
# Verify project ID is valid
python3 scripts/upload_poles.py <project_id>

# Check if consolidated data exists
ls -lh data/poles_*_latest.geojson
```

### Clear old data

```bash
# Remove old extraction data (keeps latest)
cd data
rm -f poles_*_20*.json poles_*_20*.geojson
rm -f extraction_summary_*.json consolidation_summary_*.json upload_summary_*.json
```

---

## 🔒 Safety Features

### Complete Isolation from OES Sync

- ✅ Separate codebase directory
- ✅ Separate port (3001 vs 3000)
- ✅ Separate PM2 process
- ✅ Separate logs
- ✅ Independent restart/stop
- ✅ Zero shared code

**If Poles Sync crashes → OES Sync keeps working ✅**

### Duplicate Handling

- Merges poles within 5m GPS tolerance
- Preserves most recent data
- Tracks source projects
- Records merge metadata

### Data Validation

- Validates coordinates before upload
- Checks project exists
- Handles field name variations
- Categorizes unknown status safely

---

## 📚 API Endpoints

### GET /health
Health check

**Response:**
```json
{
  "success": true,
  "service": "poles-sync-ui",
  "version": "1.0.0",
  "port": 3001,
  "timestamp": "2025-11-25T15:30:00.000Z"
}
```

### GET /api/projects
Get all projects for dropdown

**Response:**
```json
{
  "success": true,
  "projects": [
    {
      "id": "uuid",
      "name": "Project Name",
      "owner_id": "uuid",
      "created_at": "2025-01-01T00:00:00Z"
    }
  ]
}
```

### GET /api/home-projects-count
Count of Home projects

**Response:**
```json
{
  "success": true,
  "count": 45
}
```

### GET /api/stats
Get extraction statistics

**Response:**
```json
{
  "success": true,
  "stats": {
    "consolidation_date": "2025-11-25T15:00:00Z",
    "input_poles": 5270,
    "output_poles": 1255,
    "duplicates_merged": 4015,
    "layers": {
      "planted": { "count": 630 },
      "surveyed": { "count": 125 },
      "unknown": { "count": 500 }
    }
  }
}
```

### POST /api/sync
Start poles sync

**Request:**
```json
{
  "projectId": "4c2437c4-618e-435f-a125-41171bd5c4f7"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Sync started",
  "processId": 12345
}
```

---

## 🎯 Workflow

```
┌─────────────────────────────────────────────────────────┐
│  User Opens Web UI (http://72.61.166.168:3001)        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  Select Destination Project from Dropdown               │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  Click "Start Poles Sync"                               │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  sync-wrapper.sh executes pipeline:                     │
│                                                           │
│  1. extract_poles.py                                     │
│     - Scans all Home projects                            │
│     - Extracts ~5,270 poles                              │
│     - Saves to data/poles_raw_latest.json                │
│                                                           │
│  2. consolidate_poles.py                                 │
│     - Loads raw poles                                    │
│     - Merges duplicates (5m tolerance)                   │
│     - Categories by status                               │
│     - Saves 3 GeoJSON layers                             │
│                                                           │
│  3. upload_poles.py                                      │
│     - Uploads Poles_Planted.geojson (green)              │
│     - Uploads Poles_Surveyed.geojson (blue)              │
│     - Uploads Poles_Unknown.geojson (gray)               │
│     - Auto-configures styling                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  ✅ Three Colored Layers Added to QFieldCloud Project   │
└─────────────────────────────────────────────────────────┘
```

---

## 🔄 Update Procedures

### Code Updates

```bash
# Stop service
pm2 stop poles-sync

# Update code (e.g., git pull or manual edits)
# ... make changes ...

# Restart service
pm2 restart poles-sync
```

### Configuration Updates

```bash
# Edit .env
nano .env

# Restart to apply changes
pm2 restart poles-sync
```

### Dependencies Updates

```bash
# Update Node.js packages
npm update

# Restart service
pm2 restart poles-sync
```

---

## 📞 Support

**Issues:** Contact VelocityFibre team
**Documentation:** `/home/louisdup/VF/vps/hostinger/qfield/`

---

## 🎉 Success Criteria

After deployment, you should have:

- ✅ Web UI accessible at http://72.61.166.168:3001
- ✅ PM2 process running: `pm2 list` shows "poles-sync"
- ✅ Health endpoint responds: `curl http://localhost:3001/health`
- ✅ Can select projects from dropdown
- ✅ Sync completes successfully
- ✅ Three layers appear in destination project
- ✅ OES Sync (port 3000) still working independently

---

**Built by Claude Code for VelocityFibre**
**Version:** 1.0.0
**Date:** 2025-11-25
