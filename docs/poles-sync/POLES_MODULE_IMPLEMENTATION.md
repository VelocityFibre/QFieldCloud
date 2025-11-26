# Poles Sync Module - Implementation Specification

**Date:** 2025-11-25
**Status:** ✅ Approved - Ready to Build
**Estimated Time:** 8-9 days

---

## 📋 Requirements (From Jaun's Answers)

### Q1: Extract ALL Poles (~5,270) with Status Categorization
- ✅ Extract all poles (including unknown status)
- ✅ Categorize by `PolePlant` field:
  - 🟢 **Planted** (`PolePlant = 'Yes'`) → ~630 poles
  - 🔵 **Surveyed** (`PolePlant = 'No'`) → ~125 poles
  - ⚪ **Unknown** (`PolePlant = NULL`) → ~4,500 poles
- ✅ Show full scope of poles with different colors/layers

### Q2: Field Name Handling
- ✅ Primary field: `PolePlant`
- ⚠️ Handle variations (might differ between projects)
- ✅ Graceful fallback if field name varies
- ✅ Normalize to standard field in output

### Q3: Output with Project Selector
- ✅ Default: New project "Poles_Surveyed" (or "Poles_Master")
- ✅ **Dropdown selector** (like OES sync)
- ✅ User can choose any project as destination
- ✅ Can also create new project from UI

### Q4: Merge Duplicates
- ✅ Implement merge logic (GPS within 5m)
- ✅ Probably won't find many, but handle it
- ✅ Show "Duplicates merged: X" in stats

### Q5: Architecture
- ✅ **Separate port (3001)** for safety
- ✅ Independent from OES sync
- ✅ Can't break existing functionality

---

## 🏗️ Architecture Design

### System Overview

```
┌─────────────────────────────────────────────────────────┐
│              OES Sync (Port 3000)                        │
│         ✅ Working - Don't Touch                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│            Poles Sync (Port 3001)                        │
│           🆕 New Independent Module                      │
└────────────────┬────────────────────────────────────────┘
                 │
         ┌───────┴────────┐
         │                │
         ↓                ↓
┌────────────────┐   ┌────────────────┐
│ Web UI         │   │ Python Scripts │
│ - Upload       │   │ - Extract      │
│ - Select Proj  │   │ - Consolidate  │
│ - Sync Button  │   │ - Upload       │
└────────────────┘   └────────────────┘
         │                │
         └────────┬───────┘
                  │
                  ↓
┌─────────────────────────────────────────────────────────┐
│            QFieldCloud API                               │
│  - Download poles from 4 Pole Audit projects            │
│  - Upload consolidated GeoPackage                       │
│  - Auto-configure QGIS project                          │
└─────────────────────────────────────────────────────────┘
```

---

## 📁 File Structure

```
VPS: /root/poles-sync-ui/          ← NEW
├── server.js                       # Express.js (port 3001)
├── package.json
├── .env                            # Shared API token
└── public/
    └── index.html                  # Poles UI

VPS: /root/poles_sync/              ← NEW
├── scripts/
│   ├── run_poles_sync.sh           # Main orchestrator
│   ├── extract_poles.py            # Extract from 4 projects
│   ├── consolidate_poles.py        # Merge & categorize
│   ├── upload_poles_to_qfield.py   # Upload + auto-config
│   └── configure_poles_layer.py    # QGIS layer config
└── data/
    ├── extracted/                  # Temp extracted data
    ├── consolidated/               # Merged GeoPackage
    └── logs/                       # Sync logs
```

---

## 🔧 Implementation Steps

### Phase 1: Project Setup (Day 1)

**Create directory structure:**
```bash
ssh root@72.61.166.168
mkdir -p /root/poles-sync-ui/public
mkdir -p /root/poles_sync/{scripts,data/{extracted,consolidated,logs}}
```

**Create package.json:**
```json
{
  "name": "poles-sync-ui",
  "version": "1.0.0",
  "description": "QField Poles Sync Module",
  "main": "server.js",
  "scripts": {
    "start": "node server.js"
  },
  "dependencies": {
    "express": "^4.18.2",
    "dotenv": "^16.0.0"
  }
}
```

**Create .env:**
```bash
# Shared with OES sync
QFIELD_API_TOKEN=YmFcDD4fNHu5P0j2i2xCn5AVt7JjmSnJOVHntObwCHHlE35nAE0C9LuNF9N0coTk5gNLcUsvYRUb0GH0ZJT2bGcyej5Y3apeVsPS
PORT=3001
```

---

### Phase 2: Extract Script (Day 2)

**`extract_poles.py` features:**
```python
#!/usr/bin/env python3
"""
Extract poles from all Pole Audit projects

Features:
- Auto-detect projects (*_Pole_Audit)
- Download [PREFIX]Poles.gpkg from each
- Handle field name variations (PolePlant, Pole_Plant, etc.)
- Extract ALL poles (no filtering)
- Add source_project metadata
- Output: GeoJSON files
"""

def find_pole_projects():
    """List all Pole Audit projects"""
    # Query API: WHERE name LIKE '%Pole_Audit'

def extract_from_project(project_id, project_name):
    """Extract poles from one project"""
    # Download Poles.gpkg
    # Read with geopandas
    # Find status field (try: PolePlant, Pole_Plant, pole_plant)
    # Normalize field name to 'status'
    # Add metadata: source_project, extracted_at
    # Save GeoJSON

def main():
    print("Step 1: Finding Pole Audit projects...")
    projects = find_pole_projects()

    print(f"Found {len(projects)} projects")

    total_poles = 0
    for project in projects:
        poles = extract_from_project(project['id'], project['name'])
        total_poles += len(poles)
        print(f"  ✅ {project['name']}: {len(poles)} poles")

    print(f"\nTotal extracted: {total_poles}")
```

**Output:**
```
extracted/
├── poles_MAM_Pole_Audit.geojson      (1,971 poles)
├── poles_LAW_Pole_Audit.geojson      (~1,500 poles)
├── poles_ETW_Pole_Audit.geojson      (~800 poles)
└── poles_MOA_Pole_Audit.geojson      (~1,000 poles)
```

---

### Phase 3: Consolidate Script (Day 3)

**`consolidate_poles.py` features:**
```python
#!/usr/bin/env python3
"""
Consolidate poles from multiple projects

Features:
- Merge all extracted GeoJSON files
- Deduplicate by GPS (5m tolerance)
- Categorize by status (Planted/Surveyed/Unknown)
- Option to create:
  - Single layer with status attribute
  - Multiple layers by status
- Output: GeoPackage(s)
"""

def merge_duplicates(poles_gdf, tolerance=5):
    """Merge poles within 5m of each other"""
    # Use spatial index for performance
    # Group poles within tolerance
    # Merge attributes (keep most recent)
    # Use average coordinates

def categorize_by_status(poles_gdf):
    """Categorize poles by status"""
    planted = poles_gdf[poles_gdf['status'] == 'Yes']
    surveyed = poles_gdf[poles_gdf['status'] == 'No']
    unknown = poles_gdf[poles_gdf['status'].isna()]

    return {
        'planted': planted,
        'surveyed': surveyed,
        'unknown': unknown
    }

def main():
    print("Step 2: Consolidating poles...")

    # Load all
    all_poles = load_all_extracted()
    print(f"Total poles: {len(all_poles)}")

    # Deduplicate
    unique = merge_duplicates(all_poles, tolerance=5)
    duplicates = len(all_poles) - len(unique)
    print(f"Duplicates merged: {duplicates}")
    print(f"Unique poles: {len(unique)}")

    # Categorize
    categories = categorize_by_status(unique)
    print(f"\nBy status:")
    print(f"  🟢 Planted: {len(categories['planted'])}")
    print(f"  🔵 Surveyed: {len(categories['surveyed'])}")
    print(f"  ⚪ Unknown: {len(categories['unknown'])}")

    # Create GeoPackages
    # Option 1: Single layer with status attribute
    save_gpkg(unique, 'Poles_All.gpkg', layer='Poles')

    # Option 2: Separate layers
    gpkg_path = 'Poles_By_Status.gpkg'
    save_gpkg(categories['planted'], gpkg_path, layer='Poles_Planted')
    save_gpkg(categories['surveyed'], gpkg_path, layer='Poles_Surveyed')
    save_gpkg(categories['unknown'], gpkg_path, layer='Poles_Unknown')
```

**Output:**
```
consolidated/
├── Poles_All.gpkg              # Single layer, all poles
└── Poles_By_Status.gpkg        # Multiple layers by status
    ├── Poles_Planted (layer)
    ├── Poles_Surveyed (layer)
    └── Poles_Unknown (layer)
```

---

### Phase 4: Upload Script (Day 4)

**`upload_poles_to_qfield.py` features:**
```python
#!/usr/bin/env python3
"""
Upload poles to QFieldCloud and auto-configure

Features:
- Upload GeoPackage to selected project
- Auto-configure QGIS project file
- Add layers with appropriate styling:
  - Planted: Green circles
  - Surveyed: Blue circles
  - Unknown: Gray circles
- Version management (keep last 10)
"""

def upload_to_qfield(project_id, gpkg_path):
    """Upload GeoPackage"""
    # POST to /api/v1/files/{project_id}/Poles_All.gpkg/

def configure_layers(project_id, gpkg_path):
    """Auto-configure QGIS project"""
    # Download .qgs file
    # Add layers to "Poles" group (or create if not exists)
    # Configure styling:
    #   - Planted: Green (#00CC00)
    #   - Surveyed: Blue (#0066FF)
    #   - Unknown: Gray (#CCCCCC)
    # Upload modified .qgs
```

---

### Phase 5: Web UI (Days 5-6)

**Features:**
- Project dropdown (like OES sync)
- Live log streaming
- Statistics dashboard
- Status breakdown chart

**UI Layout:**
```
╔═══════════════════════════════════════════════════════════╗
║           QField Poles Sync (Port 3001)                   ║
╠═══════════════════════════════════════════════════════════╣
║  📂 Target Project                                         ║
║  ┌─────────────────────────────────────────────────────┐ ║
║  │ [Dropdown: Select Project ▼]                        │ ║
║  │ [Refresh Projects] [Create New Project]             │ ║
║  └─────────────────────────────────────────────────────┘ ║
║                                                           ║
║  [🚀 Run Poles Sync]                                      ║
║                                                           ║
║  📜 Live Logs                                             ║
║  ┌─────────────────────────────────────────────────────┐ ║
║  │ ▶ Starting poles sync...                            │ ║
║  │ 📥 Extracting from MAM_Pole_Audit...                │ ║
║  │ ✅ Extracted 1,971 poles                            │ ║
║  │ 🔄 Consolidating...                                 │ ║
║  │ ✅ Duplicates merged: 12                            │ ║
║  │ 📤 Uploading to QFieldCloud...                      │ ║
║  │ ✅ Sync complete!                                   │ ║
║  └─────────────────────────────────────────────────────┘ ║
║                                                           ║
║  📊 Statistics                                            ║
║  ┌─────────────────────────────────────────────────────┐ ║
║  │ Projects: 4         Total: 5,270                    │ ║
║  │ Duplicates: 12      Unique: 5,258                   │ ║
║  │                                                      │ ║
║  │ By Status:                                          │ ║
║  │ 🟢 Planted:    630  (12%)                           │ ║
║  │ 🔵 Surveyed:   125  (2.4%)                          │ ║
║  │ ⚪ Unknown:  4,503  (85.6%)                         │ ║
║  └─────────────────────────────────────────────────────┘ ║
╚═══════════════════════════════════════════════════════════╝
```

---

### Phase 6: Testing & Deployment (Days 7-8)

**Test cases:**
1. Extract from all 4 projects
2. Handle field name variations
3. Merge duplicates correctly
4. Categorize by status
5. Upload to test project
6. Verify layers appear in QField app
7. Test with different target projects

**Deployment:**
```bash
# Install dependencies
cd /root/poles-sync-ui
npm install

# Start with PM2
pm2 start server.js --name poles-sync
pm2 save

# Verify
curl http://localhost:3001/api/health
```

---

### Phase 7: Documentation (Day 9)

**Create:**
- User guide
- API documentation
- Troubleshooting guide
- Update DEPLOYMENT_SUMMARY.md

---

## 🎨 Layer Styling

### Color Scheme (Differentiate from OES Orange)

| Status | Color | Symbol | Visibility |
|--------|-------|--------|------------|
| **Planted** | 🟢 Green `#00CC00` | 4mm circle | Default: ON |
| **Surveyed** | 🔵 Blue `#0066FF` | 4mm circle | Default: ON |
| **Unknown** | ⚪ Gray `#999999` | 3mm circle | Default: OFF |

**Outline:** Dark gray (0.5mm) for all

---

## 📊 Expected Output (First Sync)

```
======================================================================
🗼 Poles Sync Complete!
======================================================================

📊 Summary:
   Projects scanned:        4
   Total poles extracted:   5,270
   Duplicates merged:       12
   Unique poles:            5,258

📈 By Status:
   🟢 Planted:    630 (12.0%)
   🔵 Surveyed:   125 (2.4%)
   ⚪ Unknown:  4,503 (85.6%)

📁 Output:
   File: Poles_All.gpkg (1.2 MB)
   Layers: 3 (Planted, Surveyed, Unknown)

✅ Uploaded to: [Project Name]
🌐 View at: https://qfield.fibreflow.app/projects/[project-id]

======================================================================
```

---

## 🔒 Safety Features

**Won't affect OES sync:**
- ✅ Different port (3001 vs 3000)
- ✅ Different PM2 process
- ✅ Different codebase
- ✅ Different data directory
- ✅ Can disable: `pm2 stop poles-sync`

**If poles sync crashes:**
- OES continues working ✅
- Independent restart ✅
- Logs isolated ✅

---

## 📅 Implementation Timeline

| Day | Task | Deliverable |
|-----|------|-------------|
| 1 | Project setup | Directory structure, package.json |
| 2 | Extract script | extract_poles.py working |
| 3 | Consolidate script | consolidate_poles.py working |
| 4 | Upload script | upload_poles_to_qfield.py + auto-config |
| 5 | Orchestration | run_poles_sync.sh end-to-end |
| 6-7 | Web UI | server.js + index.html (port 3001) |
| 8 | Testing | Full workflow verified |
| 9 | Documentation | User guide + deployment |

**Total: 9 days**

---

## ✅ Success Criteria

**Technical:**
- [ ] Extract all ~5,270 poles from 4 projects
- [ ] Handle field name variations gracefully
- [ ] Merge duplicates (within 5m)
- [ ] Categorize by status (3 categories)
- [ ] Upload to selected project
- [ ] Auto-configure QGIS layers
- [ ] Layers visible in QField app

**User Experience:**
- [ ] Simple UI (like OES sync)
- [ ] Project dropdown selector
- [ ] Live log streaming
- [ ] Statistics dashboard
- [ ] < 2 min total sync time

**Safety:**
- [ ] Doesn't affect OES sync
- [ ] Can run independently
- [ ] Can disable/restart separately
- [ ] Comprehensive error handling

---

## 🚀 Ready to Build!

**Approved by:** Jaun (2025-11-25)
**Start Date:** TBD
**Expected Completion:** Start + 9 days
**Risk:** Low (completely separate from OES)

---

**Prepared by:** Claude (Anthropic AI)
**Date:** 2025-11-25
**Status:** ✅ Ready to implement

