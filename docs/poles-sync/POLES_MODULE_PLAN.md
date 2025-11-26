# QField Poles Consolidation Module - Implementation Plan

**Version:** 1.0
**Date:** 2025-11-25
**Estimated Duration:** 8-14 days
**Status:** 🟡 Awaiting Requirements Clarification

---

## 🎯 Project Overview

Build a consolidation module that extracts pole data from multiple Civil QA projects in QFieldCloud, consolidates them by status (surveyed, planned, planted, etc.), and uploads to a master project for centralized visibility.

**Similar to:** OES Sync module (extract → process → upload)
**Difference:** Multi-project extraction instead of single project

---

## 📋 Prerequisites

### Information Needed from Jaun/Team

Before implementation can begin, we need answers to:

1. ✅ **Pole layer name** in Civil QA projects
2. ✅ **Status field name** and all possible values
3. ✅ **Unique identifier** for poles (or use GPS coordinates?)
4. ✅ **Output location** (new project or existing?)
5. ✅ **Layer structure** preference (one layer or multiple?)
6. ⚠️ Project naming pattern
7. ⚠️ File format (GeoPackage, Shapefile, etc.)
8. ⚠️ Other attributes to include
9. ⚠️ Sync frequency (manual, scheduled, etc.)
10. ⚠️ Integration preference (standalone or with OES sync)

**Status:** Specification document created with questions → Awaiting feedback

---

## 🏗️ Architecture Design

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                   Poles Sync UI                              │
│              (Web Interface - Port 3001?)                    │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│                 Backend Server                               │
│  • GET  /api/civil-projects  - List Civil QA projects       │
│  • GET  /api/pole-stats      - Get pole counts by status    │
│  • POST /api/poles-sync      - Run consolidation (SSE)      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│            Bash Orchestration Script                         │
│              run_poles_sync.sh                               │
└────────────────────┬────────────────────────────────────────┘
                     │
         ┌───────────┴────────────┬────────────────┐
         │                        │                │
         ↓                        ↓                ↓
┌────────────────┐   ┌────────────────┐   ┌────────────────┐
│ extract_poles  │   │ consolidate_   │   │ upload_poles_  │
│ .py            │   │ poles.py       │   │ to_qfield.py   │
│                │   │                │   │                │
│ Step 1:        │   │ Step 2:        │   │ Step 3:        │
│ - List Civil   │   │ - Deduplicate  │   │ - Create/      │
│   QA projects  │   │ - Filter by    │   │   update       │
│ - Download     │   │   status       │   │   project      │
│   pole layers  │   │ - Merge attrs  │   │ - Upload       │
│ - Extract      │   │ - Create       │   │   layers       │
│   features     │   │   GeoPackages  │   │ - Set styling  │
└────────────────┘   └────────────────┘   └────────────────┘
         │                        │                │
         └───────────┬────────────┴────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│              Data Storage on VPS                             │
│  /root/poles_sync/data/                                      │
│  ├── extracted/        - Downloaded pole data                │
│  ├── consolidated/     - Merged GeoPackages                  │
│  └── logs/             - Sync logs                           │
└─────────────────────────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│            QFieldCloud API                                   │
│  https://qfield.fibreflow.app/api/v1/                        │
│  - List projects                                             │
│  - Download files                                            │
│  - Upload files                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 📅 Implementation Phases

### Phase 1: Research & Data Analysis (1-2 days)

**Goal:** Understand current pole data structure

**Tasks:**
1. [ ] Get answers to all questions in specification
2. [ ] SSH to VPS and examine actual Civil QA projects:
   ```bash
   # List all projects
   PGPASSWORD=... psql ... -c "SELECT id, name FROM core_project WHERE name LIKE '%Civil%';"

   # Check pole layer structure
   # Download sample pole file and examine schema
   ```
3. [ ] Document findings:
   - Layer names
   - Attribute schema
   - Status values observed
   - File formats
   - Data quality issues
4. [ ] Create data dictionary (field → description)
5. [ ] Identify any data cleaning needed

**Deliverables:**
- `POLES_DATA_ANALYSIS.md` - Documentation of current data structure
- Sample pole data files for testing

---

### Phase 2: Core Extraction Script (2-3 days)

**Goal:** Build `extract_poles.py` to download pole data from all Civil QA projects

**Tasks:**
1. [ ] Create project structure:
   ```bash
   ssh root@72.61.166.168
   mkdir -p /root/poles_sync/{scripts,data/{extracted,consolidated,logs}}
   ```
2. [ ] Build `extract_poles.py`:
   - [ ] List all projects via API (filter by name pattern)
   - [ ] For each project:
     - [ ] List files in project
     - [ ] Find pole layer (by name)
     - [ ] Download file
     - [ ] Parse GeoPackage/Shapefile with GeoPandas
     - [ ] Extract features to GeoJSON
     - [ ] Add source project metadata
   - [ ] Save intermediate output: `extracted/poles_PROJECT_ID_TIMESTAMP.geojson`
   - [ ] Logging with timestamps
   - [ ] Error handling (skip failed projects, continue)
3. [ ] Test with 2-3 projects manually
4. [ ] Validate output data quality
5. [ ] Performance optimization (parallel downloads?)

**Deliverables:**
- `/root/poles_sync/scripts/extract_poles.py`
- Sample extracted data files

**Example Output:**
```json
{
  "type": "FeatureCollection",
  "metadata": {
    "source_project_id": "abc-123",
    "source_project_name": "Civil QA - Midrand North",
    "extracted_at": "2025-11-25T10:30:00Z",
    "pole_count": 123
  },
  "features": [
    {
      "type": "Feature",
      "geometry": { "type": "Point", "coordinates": [28.123, -25.998] },
      "properties": {
        "pole_id": "POLE-001",
        "status": "planted",
        "survey_date": "2025-11-20",
        "source_project": "Civil QA - Midrand North"
      }
    }
  ]
}
```

---

### Phase 3: Consolidation Logic (2-3 days)

**Goal:** Build `consolidate_poles.py` to merge poles from multiple projects

**Tasks:**
1. [ ] Build `consolidate_poles.py`:
   - [ ] Read all extracted GeoJSON files
   - [ ] Combine into single GeoDataFrame
   - [ ] **Deduplication logic:**
     ```python
     # For each pole:
     #   - Find poles within 5m (configurable threshold)
     #   - If duplicates found:
     #     - Merge attributes (keep most recent, combine notes)
     #     - Use average GPS coordinates
     #     - Concatenate source_project names
     ```
   - [ ] **Status filtering:**
     ```python
     # Split into separate datasets by status:
     poles_surveyed = df[df['status'] == 'surveyed']
     poles_planned = df[df['status'] == 'planned']
     poles_planted = df[df['status'] == 'planted']
     # ... etc
     ```
   - [ ] **Output options:**
     - Option A: Single GeoPackage with status attribute
     - Option B: Multiple GeoPackages (one per status)
   - [ ] Add metadata:
     - `consolidated_at` timestamp
     - `total_source_projects`
     - `duplicates_merged`
2. [ ] Test with sample data
3. [ ] Validate no data loss
4. [ ] Performance testing (handle 1000+ poles)

**Deliverables:**
- `/root/poles_sync/scripts/consolidate_poles.py`
- Sample consolidated GeoPackage files

**Example Output Structure:**

**Option A - Single Layer:**
```
consolidated_poles.gpkg
  └── poles (layer)
      ├── pole_id
      ├── status (surveyed|planned|planted|completed)
      ├── source_projects
      ├── geometry
      └── ... other attributes
```

**Option B - Multiple Layers:**
```
consolidated_poles.gpkg
  ├── poles_surveyed (layer)
  ├── poles_planned (layer)
  ├── poles_planted (layer)
  └── poles_completed (layer)
```

---

### Phase 4: Upload Script (1-2 days)

**Goal:** Build `upload_poles_to_qfield.py` to upload consolidated data to QFieldCloud

**Tasks:**
1. [ ] Build `upload_poles_to_qfield.py`:
   - [ ] Accept target project ID as parameter
   - [ ] Check if project exists (create if not)
   - [ ] Upload consolidated GeoPackage(s)
   - [ ] Set layer styling/symbology:
     ```python
     # Different colors per status
     surveyed = blue
     planned = yellow
     planted = green
     completed = gray
     ```
   - [ ] Versioning (timestamp in filename)
   - [ ] Cleanup old versions (keep last 10)
2. [ ] Test upload to staging project
3. [ ] Verify layers appear correctly in QFieldCloud UI
4. [ ] Test download to QField mobile app

**Deliverables:**
- `/root/poles_sync/scripts/upload_poles_to_qfield.py`
- Poles visible in QFieldCloud test project

---

### Phase 5: Orchestration Script (1 day)

**Goal:** Build `run_poles_sync.sh` to tie everything together

**Tasks:**
1. [ ] Build `run_poles_sync.sh`:
   ```bash
   #!/bin/bash
   set -e

   PROJECT_ID="${QFIELD_PROJECT_ID:-default-project-id}"

   echo "🚀 Starting Poles Consolidation Sync"
   echo "Target Project: $PROJECT_ID"

   # Step 1: Extract
   echo "📥 Step 1/3: Extracting poles from Civil QA projects..."
   python3 /root/poles_sync/scripts/extract_poles.py

   # Step 2: Consolidate
   echo "🔄 Step 2/3: Consolidating and deduplicating..."
   python3 /root/poles_sync/scripts/consolidate_poles.py

   # Step 3: Upload
   echo "📤 Step 3/3: Uploading to QFieldCloud..."
   python3 /root/poles_sync/scripts/upload_poles_to_qfield.py --project-id "$PROJECT_ID"

   echo "✅ Poles sync complete!"
   ```
2. [ ] Add error handling
3. [ ] Add logging to file
4. [ ] Test end-to-end
5. [ ] Performance measurement

**Deliverables:**
- `/root/poles_sync/scripts/run_poles_sync.sh`
- Working end-to-end automation

---

### Phase 6: Web UI (2-3 days)

**Goal:** Build web interface for poles sync (similar to OES sync UI)

**Options:**

#### Option A: Standalone UI (Port 3001)
```
/root/poles-sync-ui/
├── server.js          - Express.js server (port 3001)
├── package.json
└── public/
    └── index.html     - Poles sync UI
```

#### Option B: Integrated into OES UI (Same app, new tab)
```
/root/qfield-sync-ui/public/index.html
  - Add "Poles" tab
  - Add /api/poles-sync endpoint to existing server.js
```

**Tasks:**
1. [ ] Decide on Option A or B (get Jaun feedback)
2. [ ] Design UI mockup (see specification)
3. [ ] Build frontend:
   - [ ] Project selector (checkboxes for multiple)
   - [ ] Status filter checkboxes
   - [ ] Output configuration
   - [ ] Sync button
   - [ ] Live log viewer (SSE)
   - [ ] Statistics panel
4. [ ] Build backend API:
   - [ ] `GET /api/civil-projects` - List Civil QA projects
   - [ ] `GET /api/pole-stats` - Get pole counts
   - [ ] `POST /api/poles-sync` - Run sync with SSE streaming
5. [ ] Testing:
   - [ ] Upload simulation
   - [ ] Sync progress
   - [ ] Error handling
   - [ ] Mobile responsive

**Deliverables:**
- Working web UI
- API endpoints
- Documentation

---

### Phase 7: Testing & QA (1-2 days)

**Goal:** Comprehensive testing

**Test Cases:**
1. [ ] **End-to-end happy path:**
   - Extract from 3 projects
   - Consolidate successfully
   - Upload to target project
   - Verify in QFieldCloud
   - Download to QField mobile
2. [ ] **Error scenarios:**
   - No poles found in project
   - Invalid project ID
   - Network timeout
   - Duplicate poles
   - Missing attributes
   - Invalid status values
3. [ ] **Performance:**
   - 10 projects with 100 poles each
   - Measure sync time
   - Check memory usage
4. [ ] **Data integrity:**
   - No pole loss
   - Attributes preserved
   - Coordinates accurate
   - Status correctly filtered

**Deliverables:**
- Test results document
- Bug fixes
- Performance report

---

### Phase 8: Documentation & Deployment (1 day)

**Goal:** Document and deploy to production

**Tasks:**
1. [ ] Write user guide:
   - How to access UI
   - Step-by-step usage
   - Common issues
   - FAQ
2. [ ] Write admin guide:
   - Architecture overview
   - Maintenance procedures
   - Troubleshooting
   - Log locations
3. [ ] Security review:
   - Environment variables for API token
   - Basic auth (reuse OES credentials)
   - Rate limiting
4. [ ] Deploy to VPS:
   ```bash
   # Upload files
   rsync -avz /tmp/poles-sync-ui/ root@72.61.166.168:/root/poles-sync-ui/

   # Install dependencies
   ssh root@72.61.166.168 "cd /root/poles-sync-ui && npm install"

   # Start with PM2
   ssh root@72.61.166.168 "pm2 start /root/poles-sync-ui/server.js --name poles-sync"
   ```
5. [ ] Training session with Jaun/team

**Deliverables:**
- `POLES_MODULE_README.md`
- `POLES_TROUBLESHOOTING.md`
- Production deployment
- Trained users

---

## 📊 Resource Requirements

### Time Estimates

| Phase | Duration | Dependencies |
|-------|----------|--------------|
| 1. Research | 1-2 days | Need answers to questions |
| 2. Extract Script | 2-3 days | Phase 1 complete |
| 3. Consolidate Script | 2-3 days | Phase 2 complete |
| 4. Upload Script | 1-2 days | Phase 3 complete |
| 5. Orchestration | 1 day | Phases 2-4 complete |
| 6. Web UI | 2-3 days | Phase 5 complete |
| 7. Testing | 1-2 days | All above complete |
| 8. Documentation | 1 day | Testing complete |
| **TOTAL** | **8-14 days** | - |

### Technical Requirements

**VPS Resources:**
- Disk space: ~500 MB (pole data + logs)
- Memory: 256 MB (Node.js + Python)
- CPU: Minimal (I/O bound, not CPU)

**Software Dependencies:**
```bash
# Python packages
pip3 install geopandas fiona shapely requests python-dotenv

# Node.js packages
npm install express multer dotenv express-basic-auth helmet
```

**API Access:**
- QFieldCloud API token (10-year, same as OES sync)
- Read access to all Civil QA projects
- Write access to target consolidation project

---

## 🎯 Success Metrics

### Functional Success
- ✅ Extract poles from 5+ Civil QA projects
- ✅ Deduplicate poles within configurable radius
- ✅ Filter by status successfully
- ✅ Upload consolidated layers to QFieldCloud
- ✅ Web UI accessible and functional
- ✅ Sync completes in < 5 minutes (for ~500 poles)

### Data Quality
- ✅ No data loss (all poles accounted for)
- ✅ Attributes preserved correctly
- ✅ GPS coordinates accurate (within survey precision)
- ✅ Status values valid

### User Experience
- ✅ Jaun can run sync without SSH/command line
- ✅ Real-time progress visible
- ✅ Clear error messages
- ✅ Statistics dashboard informative

### Production Readiness
- ✅ Runs reliably without manual intervention
- ✅ Logs available for debugging
- ✅ Documented for maintenance
- ✅ Secured (auth, env vars, rate limits)

---

## 🚧 Risks & Mitigation

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **Pole data not standardized across projects** | High | Medium | Phase 1 research to identify variations, build flexible parser |
| **No unique pole ID** | Medium | Low | Use GPS coordinates for deduplication |
| **Large data volume (10k+ poles)** | Medium | Low | Implement pagination, parallel processing |
| **API rate limiting** | Medium | Medium | Add delays, throttling, retry logic |
| **Duplicate pole handling complex** | Medium | High | Start with simple 5m radius, iterate based on feedback |
| **Status values inconsistent** | Low | Medium | Map variations to standard values |
| **Integration with OES workflow unclear** | Low | High | Start standalone, integrate later if needed |

---

## 🔄 Post-Launch Enhancements (Future)

1. **Scheduled Syncs**
   - Daily automatic consolidation at 2 AM
   - Cron job or PM2 cron module

2. **Change Detection**
   - Track what changed since last sync
   - Email notifications of new poles

3. **Advanced Analytics**
   - Dashboard with charts
   - Trends over time (poles planted per week)
   - Heatmap of pole density

4. **Pole-Connection Linking**
   - Cross-reference OES connections with poles
   - Show which connections are on which poles
   - Validate planning (connection must be on planned pole)

5. **Mobile App Integration**
   - QField plugin for field status updates
   - Offline sync support

6. **Reporting**
   - Excel export of consolidated poles
   - Weekly summary emails
   - Contractor performance metrics

---

## 📞 Communication Plan

### Weekly Status Updates
- Every Monday: Status report to Jaun
- Include: Progress, blockers, ETA

### Review Points
- After Phase 1: Confirm data structure understanding
- After Phase 5: Demo basic workflow
- After Phase 7: UAT testing with Jaun

### Final Handover
- Live demo of UI
- Documentation walkthrough
- Q&A session
- Support plan (how to reach for issues)

---

## ✅ Next Actions

### Immediate (This Week):
1. ✅ Send specification to Jaun
2. ⏳ **WAITING:** Jaun answers questions in POLES_MODULE_SPECIFICATION.md
3. ⏳ Schedule kickoff call to discuss requirements

### Upon Receiving Answers:
1. Begin Phase 1: Research & Data Analysis
2. Create project structure on VPS
3. Examine actual pole data in QFieldCloud
4. Start building extraction script

---

**Plan Created By:** Claude (Anthropic AI)
**For:** Velocity Fibre - QFieldCloud Infrastructure
**Date:** 2025-11-25
**Status:** ⏳ Awaiting Requirements Clarification from Jaun

---

**This plan is subject to change based on answers to specification questions.**

