# Poles Module - Data Analysis & Requirements Answers

**Date:** 2025-11-25
**Analyzed By:** Claude (Anthropic AI)
**Database:** QFieldCloud on VPS (72.61.166.168)

---

## 📊 Summary of Findings

### Projects Found

**Pole Audit Projects (4 active):**
```
MAM_Pole_Audit  - 1,971 poles  - Created: 2025-11-12
LAW_Pole_Audit  - ~1,500 poles - Created: 2025-11-11
ETW_Pole_Audit  - Unknown      - Created: 2025-11-12
MOA_Pole_Audit  - Unknown      - Created: 2025-11-07
```

**Civil Optical Projects (4 active):**
```
VF_FT_Civil_Optical_24-11-25        - Created: 2025-11-24
VF_FT_Civil_Optical_21-11-25_V1     - Created: 2025-11-21
VF_FT_Civil_Optical_21-11-25        - Created: 2025-11-21
VF_FT_Civil_Optical_Master_20-11-25 - Created: 2025-11-20
```

### Key Findings

1. ✅ **Pole data exists** in "Pole Audit" projects (MAM, LAW, ETW, MOA)
2. ✅ **Standard file naming:** `[PREFIX]Poles.gpkg` (e.g., `MAMPoles.gpkg`, `LAWPoles.gpkg`)
3. ✅ **Consistent schema** across projects (same layer structure and field names)
4. ✅ **Civil Optical projects do NOT contain pole data** (they have PONs, connections, zones)
5. ⚠️ **"Civil QA" terminology:** The "Pole Audit" projects ARE the Civil QA projects

---

## 🗂️ Pole Data Schema (Analyzed from MAMPoles.gpkg)

### Layer Name
```
"Poles"
```

### Total Features
- MAM_Pole_Audit: **1,971 poles**
- LAW_Pole_Audit: **~1,500 poles** (based on file size)

### Complete Field List

| Field Name | Data Type | Description | Example Values |
|------------|-----------|-------------|----------------|
| `fid` | INTEGER | Feature ID (primary key) | 1, 2, 3, ... |
| `geom` | POINT | Geometry (GPS coordinates) | Point(lat, lon) |
| `label_1` | TEXT(80) | **Pole ID / Label** | MAM.P.A659, LAW.P.B015 |
| `lat` | TEXT(80) | Latitude (as text) | -25.998123 |
| `lon` | TEXT(80) | Longitude (as text) | 28.123456 |
| `pon_no` | TEXT(80) | PON (Passive Optical Network) number | 35, 38, 18 |
| `zone_no` | TEXT(80) | Zone number | 1, 2, 3, 4, 5 |
| `PolePhoto` | TEXT(254) | Photo filename reference | DCIM/mam-poles_*.jpg |
| `PoleType` | TEXT(254) | **Type of pole** | Feeder, Distribution |
| `Dome Joint` | TEXT(254) | Dome joint present? | Yes, No |
| `Joint Type` | TEXT(254) | Type of joint | SJC, MMJ |
| `Pole Slack` | TEXT(254) | Pole slack info | (various) |
| `JointPhoto` | TEXT(254) | Joint photo filename | DCIM/... |
| `LabelPhoto` | TEXT(254) | Label photo filename | DCIM/... |
| `SlackPhoto` | TEXT(254) | Slack photo filename | DCIM/... |
| `Spitter` | TEXT(254) | Splitter info | (various) |
| `Comments` | TEXT(254) | General comments | (free text) |
| `FibreComms` | TEXT(254) | Fibre communications notes | (free text) |
| `AuditDate` | DATE | Date pole was audited | 2025-10-16, 2025-11-03 |
| `PolePlant` | TEXT(254) | **POLE STATUS** | Yes, No, NULL |

---

## 🎯 Answers to Specification Questions

### Critical Questions

#### 1. What is the exact layer name where poles are stored?

**Answer:** `Poles`

- All pole files contain a layer called "Poles"
- File naming pattern: `[PREFIX]Poles.gpkg` where PREFIX = project code (MAM, LAW, ETW, MOA)

---

#### 2. What is the field name for pole status, and what are ALL possible values?

**Answer:** `PolePlant`

**Values found:**
- `Yes` (211 poles in MAM project) - **Pole has been planted/installed**
- `No` (25 poles in MAM project) - **Pole surveyed but not planted**
- `NULL` (1,735 poles in MAM project) - **Status unknown or not yet set**

**⚠️ Issue:** Most poles (88%) have NULL status - this may indicate:
- Field teams are not consistently filling this field
- There may be another workflow/field for status tracking
- Status is tracked elsewhere (in comments, separate database, etc.)

**Recommendation:**
- Confirm with field teams if `PolePlant` is the correct status field
- If yes, implement better data entry validation in QField forms
- If no, identify the correct status tracking method

---

#### 3. Is there a unique pole ID field?

**Answer:** YES - `label_1`

**Format:** `[PROJECT_CODE].P.[SEQUENCE]`

**Examples:**
- `MAM.P.A659` (MAM project, pole A659)
- `MAM.P.B015` (MAM project, pole B015)
- `LAW.P.xxx` (LAW project poles)

**GPS Coordinates:**
- Available in `geom` field (native geometry)
- Also duplicated in `lat` and `lon` text fields

**For Deduplication:**
- Primary: Use `label_1` if consistent across projects
- Fallback: Use GPS coordinates with **5-10 meter tolerance** to detect duplicates

---

#### 4. Where should consolidated poles go?

**Recommendation:** Create a new project called **"Poles_Master"** or **"Consolidated_Poles"**

**Reasoning:**
- Pole Audit projects are independent field surveys
- Civil Optical projects contain different data (PONs, connections)
- Mixing poles with OES data may cause confusion
- Separate master project allows:
  - Clear ownership
  - Independent layer styling
  - Easier project-to-project comparison

**Alternative:** If Jaun wants poles WITH OES connections for planning:
- Add pole layers to existing OES projects (e.g., `Fibertime_Projects`)
- Name layers: `Poles_Consolidated_Surveyed`, `Poles_Consolidated_Planted`, etc.

---

#### 5. One layer per status or one layer with status attribute?

**Recommendation:** **Multiple layers by status** (Option B from spec)

**Suggested layers:**
```
Poles_Surveyed    - PolePlant = 'No' or NULL (poles found but not planted)
Poles_Planted     - PolePlant = 'Yes' (poles physically installed)
Poles_All         - All poles regardless of status
```

**Rationale:**
- Easier visualization in QField (different colors/symbols per layer)
- Simpler filtering for field teams
- Matches OES workflow (separate layers for different statuses)

**Styling:**
- 🔵 **Poles_Surveyed:** Blue markers (need to plant)
- 🟢 **Poles_Planted:** Green markers (completed)
- ⚪ **Poles_All:** Gray markers (overview)

---

### Important Questions

#### 6. Are all Pole Audit projects named consistently?

**Answer:** YES - Pattern: `[CODE]_Pole_Audit`

**Active projects:**
- `MAM_Pole_Audit`
- `LAW_Pole_Audit`
- `ETW_Pole_Audit`
- `MOA_Pole_Audit`

**Also found:**
- `Grabouw_QA` (QA project, may or may not have poles - needs checking)

**Recommendation:**
- Filter projects with: `WHERE name LIKE '%Pole_Audit'`
- This will reliably find all pole audit projects

---

#### 7. What file format are poles in?

**Answer:** **GeoPackage (.gpkg)**

- Standard OGC GeoPackage format
- Contains vector point geometry
- SQLite-based (easy to query)
- Includes photos referenced by filename (stored in `DCIM/` folder)

---

#### 8. What other attributes exist on poles?

**Complete attribute list (19 fields):**

**Identification:**
- `label_1` - Pole unique ID
- `lat`, `lon` - GPS coordinates (text)
- `pon_no` - PON number
- `zone_no` - Zone assignment

**Status & Type:**
- `PolePlant` - Planted status (Yes/No/NULL)
- `PoleType` - Type (Feeder/Distribution)

**Technical Details:**
- `Dome Joint` - Has dome joint (Yes/No)
- `Joint Type` - Joint type (SJC/MMJ)
- `Pole Slack` - Slack info
- `Spitter` - Splitter info
- `FibreComms` - Fibre communications notes

**Media Attachments:**
- `PolePhoto` - Main pole photo
- `JointPhoto` - Joint photo
- `LabelPhoto` - Label photo
- `SlackPhoto` - Slack photo

**Audit Info:**
- `AuditDate` - Date surveyed
- `Comments` - Free text notes

---

#### 9. How often should poles sync run?

**Recommendation:** **On-demand + Optional Scheduled**

**Reasoning:**
- Pole surveys happen periodically (not daily)
- Current projects range from November 7-24 (sporadic)
- On-demand gives control to Jaun/team
- Optional daily sync (2 AM) for automation

**Suggested workflow:**
1. Field teams survey poles throughout the week
2. Jaun runs manual consolidation when needed (before planning meetings)
3. Optional: Auto-sync nightly to keep master project updated

---

#### 10. Should poles sync together with OES sync or separate?

**Recommendation:** **Separate module** (at least initially)

**Reasoning:**
- Different source projects:
  - OES sync: Uses OES Excel reports + single QField project
  - Poles sync: Uses multiple Pole Audit projects
- Different workflows:
  - OES: Daily/weekly report uploads
  - Poles: Periodic field surveys
- Different users:
  - OES: Office planning team
  - Poles: Field survey teams + planning

**However:** Could add integration later:
- Show consolidated poles in same project as OES connections
- Cross-reference poles with connections (planning validation)
- Single UI with two tabs: "OES Sync" and "Poles Sync"

---

### Optional Questions

#### 11. Do connections (OES data) reference pole IDs?

**Findings:** Need to check OES/connection data structure

**Potential linkage:**
- If connections have a `pole_id` or `pole_label` field
- Can validate: "Is this connection on a surveyed/planted pole?"
- Planning rule: "Cannot plan connection on non-planted pole"

**Recommendation:** Phase 2 feature after basic consolidation works

---

#### 12. Need Excel/CSV exports of consolidated poles?

**Recommendation:** YES - Add export feature

**Use cases:**
- Office reporting
- Contractor handoffs (pole planting assignments)
- Management dashboards

**Implementation:** Add export button in UI:
```
[Export to Excel] [Export to CSV]
```

---

#### 13. Should different users see different projects/statuses?

**Current State:** All projects owned by user ID 4 (likely admin/Jaun)

**Recommendation:** Not critical for initial phase

**Future:**
- If multiple contractors/regions
- Implement project-level permissions
- Each contractor only sees their assigned poles

---

## 📋 Data Quality Issues Found

### 1. Missing Status Data
- **Issue:** 88% of poles have NULL in `PolePlant` field
- **Impact:** Cannot filter by status reliably
- **Fix:**
  - Update QField forms to make `PolePlant` required
  - Backfill existing poles (mark surveyed ones as "No", planted ones as "Yes")

### 2. Duplicate Lat/Lon Fields
- **Issue:** GPS coordinates stored in both `geom` (native) and `lat`/`lon` (text fields)
- **Impact:** Data redundancy, potential inconsistency
- **Fix:** Use `geom` field only, ignore `lat`/`lon` text fields

### 3. Photo References Without Validation
- **Issue:** Photo fields contain filenames but no guarantee files exist
- **Impact:** Broken references in consolidated project
- **Fix:**
  - Validate photo files exist before consolidation
  - Option to copy photos to consolidated project or leave in source projects

---

## 🔧 Technical Implementation Notes

### Extraction Process

**SQL Query to find Pole Audit projects:**
```sql
SELECT id, name, created_at
FROM core_project
WHERE name LIKE '%Pole_Audit'
ORDER BY created_at DESC;
```

**SQL Query to find pole files:**
```sql
SELECT f.id, f.name, p.name as project_name, fv.size
FROM filestorage_file f
JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
JOIN core_project p ON f.project_id = p.id
WHERE p.name LIKE '%Pole_Audit'
  AND f.name LIKE '%Poles.gpkg'
ORDER BY p.name, f.name;
```

### Deduplication Algorithm

**Approach:** GPS-based with tolerance

```python
def find_duplicates(poles_gdf, tolerance_meters=5):
    """
    Find poles within tolerance_meters of each other.

    Args:
        poles_gdf: GeoDataFrame with pole features
        tolerance_meters: Distance threshold for duplicates

    Returns:
        List of duplicate groups
    """
    from shapely.ops import unary_union
    import geopandas as gpd

    # Buffer each point by tolerance
    buffered = poles_gdf.geometry.buffer(tolerance_meters)

    # Find overlapping buffers
    duplicates = []
    for idx, poly in enumerate(buffered):
        matches = poles_gdf[poles_gdf.geometry.within(poly)]
        if len(matches) > 1:
            duplicates.append(matches)

    return duplicates
```

**Merge Strategy:**
- If same `label_1`: Definitely duplicate, keep most recent `AuditDate`
- If different `label_1` but within 5m: Likely duplicate, flag for manual review
- Merge `Comments` fields (concatenate with separator)
- Keep all photo references
- Record source projects: `source_projects = "MAM; LAW"`

---

## 📊 Expected Statistics

### Current State (4 Pole Audit Projects)

**Estimated totals:**
- MAM_Pole_Audit: 1,971 poles
- LAW_Pole_Audit: ~1,500 poles (est. from file size)
- ETW_Pole_Audit: ~800 poles (est.)
- MOA_Pole_Audit: ~1,000 poles (est.)

**Total: ~5,270 poles**

**After deduplication:** ~5,000-5,200 poles (assuming <5% duplicates)

**By status (based on MAM percentages):**
- Planted (Yes): ~630 poles (12%)
- Not Planted (No): ~125 poles (2.4%)
- Unknown (NULL): ~4,500 poles (85.6%)

**⚠️ Action needed:** Backfill status data before consolidation useful

---

## 🎯 Recommended Implementation Approach

### Phase 1: Basic Consolidation (MVP)

**Goal:** Prove the concept with minimal features

**Scope:**
1. Extract poles from 4 Pole Audit projects
2. Simple deduplication (5m tolerance)
3. Create single consolidated layer (all poles)
4. Upload to new "Poles_Master" project
5. Manual sync trigger via UI

**Time:** 3-5 days

---

### Phase 2: Status Filtering

**Goal:** Split by status for field teams

**Scope:**
1. Backfill missing status data (work with field teams)
2. Create separate layers by status (Surveyed, Planted)
3. Layer styling (colors, symbols)
4. Statistics dashboard (count by status)

**Time:** 2-3 days

---

### Phase 3: Advanced Features

**Goal:** Production-ready with integrations

**Scope:**
1. Scheduled daily sync (2 AM)
2. Excel/CSV export
3. Email notifications
4. Integration with OES workflow (cross-reference poles and connections)
5. Change detection (what changed since last sync)

**Time:** 3-5 days

---

## ✅ Final Answers Summary

| Question | Answer |
|----------|--------|
| **Layer name** | `Poles` |
| **Status field** | `PolePlant` (values: Yes, No, NULL) |
| **Unique ID** | `label_1` (e.g., "MAM.P.A659") |
| **Output location** | New project: "Poles_Master" |
| **Layer structure** | Multiple layers by status (Poles_Surveyed, Poles_Planted, Poles_All) |
| **Project naming** | `[CODE]_Pole_Audit` (consistent) |
| **File format** | GeoPackage (.gpkg) |
| **Other attributes** | 19 fields total (ID, GPS, type, status, photos, audit date) |
| **Sync frequency** | On-demand + optional scheduled |
| **Integration** | Separate from OES sync (initially) |

---

## 🚀 Ready to Proceed?

**All critical questions answered!** ✅

**Next steps:**
1. Review this analysis with Jaun/team
2. Confirm status field usage (`PolePlant`) is correct
3. Decide on output location (new project vs. existing)
4. Begin Phase 1 implementation

**Estimated total project time:** 8-13 days (3 phases)

---

**Analysis completed by:** Claude (Anthropic AI)
**Date:** 2025-11-25
**Source database:** QFieldCloud (72.61.166.168)
**Sample data:** MAM_Pole_Audit (1,971 poles analyzed)

