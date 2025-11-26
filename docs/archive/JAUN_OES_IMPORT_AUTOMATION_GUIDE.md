# Jaun OES Import & Activation Tracking - Automation Guide

**Version:** 1.0
**Date:** 2025-11-21
**Status:** DRAFT - Awaiting Clarifications

---

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Current Manual Process](#current-manual-process)
3. [Data Sources & Structure](#data-sources--structure)
4. [Key Findings from Analysis](#key-findings-from-analysis)
5. [Critical Questions to Answer](#critical-questions-to-answer)
6. [Proposed Automation Workflow](#proposed-automation-workflow)
7. [Technical Implementation Plan](#technical-implementation-plan)
8. [Next Steps](#next-steps)

---

## Executive Summary

**Goal:** Automate the process of importing Nokia OES reports, matching them with HLD Home Connections data, and generating outputs for the Activation team to identify:
- Active users (already connected)
- Remaining scope (connections still to be activated)

**Current Status:** Manual process using Excel VLOOKUP takes significant time and is error-prone.

**Proposed Solution:** Python automation script that processes OES reports, performs matching, and generates CSV/Shapefiles for QGIS/QFIELD import.

---

## Current Manual Process

### Step-by-Step (Jaun's Current Workflow)

1. **Receive Nokia OES Report**
   - Format: CSV export from Nokia OES system
   - Frequency: Unknown (needs confirmation)
   - Contains: Active fiber connections with coordinates

2. **Open Excel and Prepare Data**
   - Copy/paste OES report data into Excel
   - Open existing "Home_Connections_All" dataset (HLD data)
   - Clean data to show only home connection labels with coordinates

3. **Perform VLOOKUP Matching**
   - Use Excel VLOOKUP to match Drop Numbers between OES and HLD
   - Manually filter to identify active users
   - Mark matched connections in "Vlook" column

4. **Export Active Users**
   - Save matched/active users as CSV or shapefile
   - Import back into QGIS/QFIELD

5. **Identify Remaining Scope**
   - Manually identify Home Connections NOT in OES report
   - Create separate layer showing what still needs activation
   - Share with Activation team to focus efforts

6. **Use in Field**
   - Activation team uses QFIELD to:
     - See which homes are already active
     - Focus on remaining scope
     - Return to problematic installs

---

## Data Sources & Structure

### 1. Nokia OES Report
**File:** `VELOCITY OES REPORT 20 NOV 2025.xlsx`

**Records:** 3,589 active connections

**Columns:**
| Column Name | Type | Description | Sample Value |
|------------|------|-------------|--------------|
| Drop Number | Text | Unique drop identifier | DR1751267 |
| Serial Number | Text | ONT device serial | ALCLB472D46E |
| Timestamp | DateTime | Activation timestamp | 2025-11-18 10:32:06 |
| OLT Address | Text | OLT equipment address | - |
| ONT Rx SIG (dBm) | Text | Signal strength ONT | -19.96 |
| Link Budget ONT->OLT (dB) | Float | Link budget upstream | - |
| OLT Rx SIG (dBm) | Text | Signal strength OLT | - |
| Link Budget OLT->ONT (dB) | Float | Link budget downstream | - |
| Status | Text | Connection status | Active |
| Latitude | Float | GPS latitude | -26.382458 |
| Longitude | Float | GPS longitude | 27.811703 |
| Current ONT RX | Float | Current signal reading | -19.956785 |
| Team | Text | Installation team | law20 |

**Key Insights:**
- All 3,589 records have Status = "Active"
- All records have valid coordinates
- Teams: law1-law20, moa1, lamzet1
- Date range: Aug 2025 - Nov 2025

### 2. Home_Connections_All
**File:** `Home_Connections_All.xlsx`

**Records:** 50,554 planned home connections

**Columns:**
| Column Name | Type | Description | Sample Value |
|------------|------|-------------|--------------|
| Pole Nr | Text | Drop/Pole number (matches OES Drop Number) | DR1734367 |
| Vlook | Text | Manual VLOOKUP result (empty if not active) | DR1734367 |
| lat | Float | GPS latitude | -26.382591 |
| lon | Float | GPS longitude | 27.808495 |

**Key Insights:**
- 3,350 records have Vlook values populated (manually matched)
- 47,204 records have empty Vlook (not yet activated)
- This appears to be HLD (High Level Design) planning data

**QUESTION:** Is this the "HLD Home" layer from QGIS/QField tracker?

---

## Key Findings from Analysis

### Data Matching Results

| Category | Count | Description |
|----------|-------|-------------|
| **Total HLD Home Connections** | 50,554 | All planned connections |
| **Total OES Active Connections** | 3,589 | Currently active |
| **Matched Connections** | 3,349 | In both OES and HLD |
| **OES Only (Not in HLD)** | 240 | Active but not in planning data |
| **HLD Only (Remaining Scope)** | 47,202 | Planned but not yet activated |

### The 240 "Mystery" Connections

**File Created:** `OES_NOT_IN_HOME_CONNECTIONS.csv`

These 240 connections are:
- ✅ Active in Nokia OES
- ❌ NOT in Home_Connections_All

**Possible Explanations:**
1. **New installations** activated after HLD planning data was created
2. **Missing from original HLD** (unplanned connections)
3. **Data entry errors** in Drop Number
4. **Different project/area** not part of this HLD scope
5. **Test/temporary connections**

**Team Breakdown:**
- law20: 43 connections
- law19: 35 connections
- law14: 28 connections
- law5: 25 connections
- law4: 24 connections
- Others: 85 connections

**Geographic Anomaly:**
- 1 connection (DR075657) has Cape Town coordinates instead of Johannesburg
- Likely a data error or wrong project

**CRITICAL QUESTION:** What should be done with these 240 connections?

---

## Critical Questions to Answer

### 🔴 Priority 1: Process Understanding

#### Q1: Data Source Confirmation
**Question:** Is "Home_Connections_All.xlsx" the same as the "HLD Home" layer in QGIS/QField tracker?
- [ ] Yes, it's the HLD Home layer
- [ ] No, it's a different dataset
- [ ] It's derived from HLD Home but processed

**Why it matters:** Need to know if we should read from QGIS layers or expect Excel files.

#### Q2: OES Report Frequency
**Question:** How often does Jaun receive Nokia OES reports?
- [ ] Daily
- [ ] Weekly
- [ ] Monthly
- [ ] Ad-hoc/on-demand

**Why it matters:** Determines if automation should be scheduled or manual-trigger.

#### Q3: The 240 "Extra" Connections
**Question:** What should happen with OES connections NOT in HLD data?
- [ ] Flag them as "New - Add to HLD"
- [ ] Report as anomalies for investigation
- [ ] Ignore them (not part of this project scope)
- [ ] Create separate output file
- [ ] Other: _______

**Why it matters:** Affects output file structure and validation logic.

### 🟡 Priority 2: Output Requirements

#### Q4: Output Format
**Question:** What format(s) does Jaun need for the output files?
- [ ] CSV only
- [ ] Shapefile only
- [ ] GeoPackage (GPKG) only
- [ ] Multiple formats (CSV + Shapefile)
- [ ] Other: _______

**Why it matters:** Determines what libraries and conversions are needed.

#### Q5: Output Files Needed
**Question:** Confirm the two output files:

**File 1: Active Connections**
- Description: Connections found in both OES and HLD
- Record count: ~3,349
- Use case: Show activation team what's already done
- Confirm: [ ] Yes [ ] No

**File 2: Remaining Scope**
- Description: HLD connections NOT in OES (not yet activated)
- Record count: ~47,202
- Use case: Show activation team what still needs work
- Confirm: [ ] Yes [ ] No

**Additional files needed?**
- [ ] File 3: OES-only connections (the 240 "mystery" ones)
- [ ] File 4: Signal quality report (connections with poor signal)
- [ ] File 5: Team-specific breakdowns
- [ ] Other: _______

#### Q6: Data Fields to Include
**Question:** What fields should be in the output files?

**For Active Connections (matched):**
- [ ] Drop Number/Pole Nr
- [ ] Coordinates (lat/lon)
- [ ] Team name
- [ ] Activation timestamp
- [ ] Serial Number
- [ ] Signal strength
- [ ] All OES fields
- [ ] Custom: _______

**For Remaining Scope (not activated):**
- [ ] Pole Nr
- [ ] Coordinates (lat/lon)
- [ ] Distance to nearest active connection
- [ ] Assigned team (if available)
- [ ] Custom: _______

### 🟢 Priority 3: Automation & Integration

#### Q7: Automation Trigger
**Question:** How should the automation run?

**Option A: Manual Script**
- Jaun places new OES report in a folder
- Runs a Python script
- Script processes and generates outputs

**Option B: Scheduled Automation**
- Script runs daily/weekly automatically
- Checks for new OES reports
- Processes if found

**Option C: Web Interface**
- Jaun uploads OES report via web form
- System processes in background
- Downloads results

**Option D: API Integration**
- Direct connection to Nokia OES system
- Automatic data pull
- Fully automated

Preferred option: [ ] A [ ] B [ ] C [ ] D

**Why it matters:** Determines infrastructure and user interface requirements.

#### Q8: QGIS/QField Integration
**Question:** After generating output files, what happens next?

- [ ] Files saved to folder, Jaun imports manually to QGIS
- [ ] Files automatically uploaded to QField project
- [ ] Files replace existing layers in QGIS project
- [ ] Files create new dated layers (e.g., "Active_2025-11-21")
- [ ] Direct import into database (PostGIS)
- [ ] Other: _______

**Why it matters:** Determines if we need database integration or just file generation.

#### Q9: Existing Layer Names
**Question:** What are the layer names in QGIS/QField for:
- Active connections layer: _______
- Remaining scope layer: _______
- HLD Home connections layer: _______

**Why it matters:** Need to know what to update/replace.

### 🔵 Priority 4: Validation & Quality

#### Q10: Coordinate System
**Question:** What coordinate system/projection is used?
- [ ] WGS84 (EPSG:4326) - GPS coordinates
- [ ] South African CRS (EPSG:2046, Hartebeesthoek94)
- [ ] Other: _______

**Why it matters:** Ensures coordinate compatibility with QGIS.

#### Q11: Data Validation Rules
**Question:** What validations should be performed?

- [ ] Check for duplicate Drop Numbers
- [ ] Validate coordinates are in correct geographic area
- [ ] Flag poor signal strength (below -X dBm)
- [ ] Check for missing required fields
- [ ] Identify connections with old timestamps (stale data)
- [ ] Other: _______

#### Q12: Error Handling
**Question:** What should happen when errors occur?

- [ ] Generate error report but continue processing
- [ ] Stop and alert Jaun
- [ ] Skip invalid records and log them
- [ ] Other: _______

---

## Proposed Automation Workflow

### Phase 1: Data Ingestion
```
1. Receive/locate Nokia OES Report (Excel/CSV)
2. Load Home_Connections_All.xlsx (HLD data)
3. Validate file formats and required columns
4. Check for data quality issues
```

### Phase 2: Data Processing
```
1. Standardize column names and data types
2. Clean data (trim spaces, handle nulls)
3. Match OES Drop Numbers to HLD Pole Numbers
4. Classify records into categories:
   - Matched (Active)
   - Remaining Scope (Not Active)
   - OES-only (Anomalies)
```

### Phase 3: Output Generation
```
1. Generate Active Connections file
   - Format: CSV / Shapefile / GPKG
   - Include: [fields from Q6]

2. Generate Remaining Scope file
   - Format: CSV / Shapefile / GPKG
   - Include: [fields from Q6]

3. Generate Anomaly Report (optional)
   - OES connections not in HLD
   - Recommendations for action

4. Generate Summary Report
   - Statistics and metrics
   - Data quality issues
   - Team breakdowns
```

### Phase 4: Integration (if required)
```
1. Upload to QField project / Database
2. Update existing layers OR create new ones
3. Notify Jaun of completion
4. Archive input files with timestamp
```

---

## Technical Implementation Plan

### Technology Stack

**Core:**
- Python 3.x
- pandas (data processing)
- geopandas (geospatial operations)

**Geospatial:**
- fiona (shapefile I/O)
- pyproj (coordinate transformations)
- shapely (geometry operations)

**Database (if needed):**
- psycopg2 (PostgreSQL/PostGIS)
- SQLAlchemy (ORM)

**Optional:**
- Flask/FastAPI (web interface)
- Celery (background tasks)
- Docker (containerization)

### Script Structure

```
jaun_oes_automation/
├── config/
│   ├── config.yaml           # Configuration settings
│   └── field_mappings.yaml   # Column mappings
├── src/
│   ├── ingest.py             # Load and validate input files
│   ├── process.py            # Data matching and classification
│   ├── export.py             # Generate output files
│   ├── validate.py           # Data quality checks
│   └── integrate.py          # QField/DB integration
├── data/
│   ├── input/                # OES reports drop here
│   ├── output/               # Generated files
│   └── archive/              # Processed files archive
├── logs/
│   └── automation.log        # Execution logs
├── tests/
│   └── test_*.py             # Unit tests
├── requirements.txt
├── run_automation.py         # Main entry point
└── README.md
```

### Sample Configuration (config.yaml)

```yaml
# Input files
input:
  oes_report_path: "./data/input/"
  oes_report_pattern: "*OES REPORT*.xlsx"
  hld_home_path: "./data/input/Home_Connections_All.xlsx"

# Column mappings
columns:
  oes:
    drop_number: "Drop Number"
    latitude: "Latitude"
    longitude: "Longitude"
    status: "Status"
    team: "Team"
    timestamp: "Timestamp"

  hld:
    pole_number: "Pole Nr"
    latitude: "lat"
    longitude: "lon"
    vlook: "Vlook"

# Output settings
output:
  formats: ["csv", "gpkg"]  # Options: csv, shapefile, gpkg
  path: "./data/output/"
  coordinate_system: "EPSG:4326"

  active_connections:
    filename: "Active_Connections_{date}"
    fields: ["drop_number", "coordinates", "team", "timestamp"]

  remaining_scope:
    filename: "Remaining_Scope_{date}"
    fields: ["pole_number", "coordinates"]

  anomalies:
    generate: true
    filename: "OES_Not_In_HLD_{date}"

# Validation rules
validation:
  check_duplicates: true
  validate_coordinates: true
  coordinate_bounds:
    lat_min: -27.0
    lat_max: -26.0
    lon_min: 27.0
    lon_max: 28.0
  flag_poor_signal: true
  signal_threshold: -25  # dBm

# Integration
integration:
  enabled: false  # Set to true when QField integration ready
  method: "database"  # Options: database, file_upload
  database:
    host: "localhost"
    port: 5433
    database: "qfieldcloud_db"
```

---

## Next Steps

### Immediate Actions Required

1. **Answer Critical Questions**
   - Review Priority 1 questions (Q1-Q3)
   - Provide answers to shape automation approach

2. **Review 240 Anomaly Connections**
   - Open `OES_NOT_IN_HOME_CONNECTIONS.csv`
   - Determine root cause and desired handling

3. **Confirm Output Requirements**
   - Specify exact output formats needed
   - Define required fields for each output

4. **Test Data Preparation**
   - Confirm sample files are representative
   - Identify any edge cases or special scenarios

### Development Phases

#### Phase 1: Proof of Concept (1-2 days)
- [ ] Simple Python script for basic matching
- [ ] CSV output only
- [ ] Manual execution
- [ ] Test with provided sample data

#### Phase 2: Core Automation (3-5 days)
- [ ] Add multiple output formats (Shapefile/GPKG)
- [ ] Implement validation rules
- [ ] Add error handling and logging
- [ ] Generate summary reports

#### Phase 3: Integration (2-3 days)
- [ ] QField/Database integration
- [ ] Automated file pickup
- [ ] Email/notification system

#### Phase 4: Production Deployment (1-2 days)
- [ ] Testing with real data
- [ ] Documentation for Jaun
- [ ] Training/handover
- [ ] Monitoring setup

---

## Appendix

### A. Sample Data Files
- `VELOCITY OES REPORT 20 NOV 2025.xlsx` (3,589 records)
- `Home_Connections_All.xlsx` (50,554 records)
- `OES_NOT_IN_HOME_CONNECTIONS.csv` (240 anomalies)

### B. Team Codes
Based on OES data, the following teams are active:
- law1 through law20 (Johannesburg area teams)
- moa1 (Moanda?)
- lamzet1 (Unknown location)

### C. Geographic Bounds
Primary coverage area appears to be:
- Latitude: -26.3 to -26.4
- Longitude: 27.7 to 27.9
- Estimated: Johannesburg East area

One outlier:
- DR075657 in Cape Town area (lat: -34.00, lon: 18.67)

### D. Questions Log

| # | Question | Asked | Answered | Answer |
|---|----------|-------|----------|--------|
| Q1 | Is Home_Connections_All = HLD Home? | 2025-11-21 | - | - |
| Q2 | OES report frequency? | 2025-11-21 | - | - |
| Q3 | What to do with 240 OES-only connections? | 2025-11-21 | - | - |
| Q4 | Output format preference? | 2025-11-21 | - | - |
| Q5 | Confirm output files needed? | 2025-11-21 | - | - |
| Q6 | Fields to include in outputs? | 2025-11-21 | - | - |
| Q7 | Automation trigger method? | 2025-11-21 | - | - |
| Q8 | QGIS/QField integration needs? | 2025-11-21 | - | - |
| Q9 | Existing layer names? | 2025-11-21 | - | - |
| Q10 | Coordinate system? | 2025-11-21 | - | - |
| Q11 | Validation rules needed? | 2025-11-21 | - | - |
| Q12 | Error handling approach? | 2025-11-21 | - | - |

---

## Document Control

**Last Updated:** 2025-11-21
**Version:** 1.0
**Status:** DRAFT - Awaiting Clarifications
**Next Review:** After Q1-Q12 answered
**Owner:** Louis & Jaun

---

*This is a living document. Update as new information becomes available.*
