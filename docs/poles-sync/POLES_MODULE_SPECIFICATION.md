# QField Poles Consolidation Module - Specification

**Version:** 1.0 DRAFT
**Date:** 2025-11-25
**Status:** 🟡 Requirements Gathering

---

## 📋 Executive Summary

### Purpose
Create a consolidated view of all surveyed and planned utility poles across multiple QField projects, integrating with the existing OES sync system to provide field teams with a complete picture of infrastructure status.

### Problem Statement
Currently:
- Poles are surveyed and captured across multiple individual Civil QA projects
- Data is fragmented across different QField projects
- No central view of all poles with their status (surveyed, planned, planted, etc.)
- Difficult to track which poles have been completed vs. pending
- Planning and as-built updates require manual consolidation

### Proposed Solution
Build a module that:
1. Extracts pole data from multiple QField projects
2. Consolidates into a single master dataset
3. Tracks pole status lifecycle (surveyed → planned → planted → completed)
4. Integrates with OES sync workflow
5. Provides separate layers for different pole statuses
6. Updates automatically or on-demand

---

## 🎯 Requirements (Subject to Clarification)

### Functional Requirements

#### FR1: Pole Data Extraction
- **Description:** Extract pole data from all Civil QA projects in QFieldCloud
- **Questions:**
  1. Are poles stored in a specific layer name? (e.g., "Poles", "Civil_Poles", "Utility_Poles")
  2. What file format are poles in? (GeoPackage, Shapefile, GeoJSON?)
  3. Are all projects named with a consistent pattern? (e.g., "Civil QA - [Project Name]")
  4. Should we extract from ALL projects or only specific ones?

#### FR2: Pole Attributes/Fields
- **Description:** Identify which pole attributes to track
- **Questions:**
  1. What fields/columns exist on pole features? (e.g., pole_id, status, height, material)
  2. Is there a unique identifier for each pole? (pole_id, qfield_id, coordinates?)
  3. What status values exist? (surveyed, planned, planted, installed, completed?)
  4. Are there date fields? (survey_date, install_date, completion_date?)
  5. Any location/addressing fields? (street, suburb, gps_accuracy?)
  6. Other relevant attributes: (pole_type, material, height, owner, contractor?)

#### FR3: Pole Status Lifecycle
- **Description:** Track pole progression through statuses
- **Questions:**
  1. What are ALL possible pole statuses in your workflow?
     - [ ] Surveyed (initial field survey)
     - [ ] Planned (engineering planning)
     - [ ] Approved (design approved)
     - [ ] Scheduled (installation scheduled)
     - [ ] Planted (physically installed)
     - [ ] Inspected (QA inspection)
     - [ ] Completed (fully done)
     - [ ] Other: _______________
  2. Can a pole have multiple statuses? (e.g., both "surveyed" AND "planned")
  3. Or is it a single status that changes over time?
  4. Who updates pole status? (field teams, office planners, both?)

#### FR4: Consolidation Strategy
- **Description:** How to merge poles from multiple projects
- **Questions:**
  1. Can the same physical pole appear in multiple projects?
  2. If yes, how do we identify duplicates? (GPS coordinates within X meters?)
  3. If duplicate, which record takes precedence? (most recent, specific project, manual merge?)
  4. Should we keep history of status changes? (audit trail)

#### FR5: Output Format
- **Description:** Where consolidated data goes
- **Questions:**
  1. Should consolidated poles be:
     - [ ] A new QField project called "Poles Master" or similar?
     - [ ] Layers added to existing projects (e.g., OES project)?
     - [ ] Separate layers per status (Poles_Surveyed, Poles_Planned, Poles_Planted)?
     - [ ] All in one layer with status attribute?
  2. Should output include:
     - [ ] Source project name (where pole was surveyed)?
     - [ ] Last updated timestamp?
     - [ ] History of status changes?

#### FR6: Integration with OES Sync
- **Description:** How poles module interacts with OES workflow
- **Questions:**
  1. Should poles sync run:
     - [ ] Together with OES sync (same UI, same time)?
     - [ ] Separately (different button)?
     - [ ] Scheduled (daily/weekly)?
     - [ ] On-demand only?
  2. Should poles appear in same project as OES connections?
  3. Any relationship between poles and connections? (connections reference pole_id?)

#### FR7: Update Frequency
- **Description:** How often consolidated data updates
- **Questions:**
  1. How often are poles surveyed/updated in field?
  2. How quickly do you need to see updates? (real-time, hourly, daily?)
  3. Is manual trigger sufficient or need automation?

---

## 🏗️ Proposed Architecture

### Option A: Standalone Poles Sync

```
┌─────────────────────────────────────────────────────────┐
│              Poles Consolidation Module                  │
│          (Separate from OES Sync)                        │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴────────────┐
         │                        │
         ↓                        ↓
┌────────────────────┐   ┌────────────────────┐
│ Extract Poles      │   │ Filter by Status   │
│ from all Civil QA  │   │ (surveyed, planned,│
│ projects           │   │ planted, etc.)     │
└────────┬───────────┘   └─────────┬──────────┘
         │                         │
         └──────────┬──────────────┘
                    ↓
         ┌────────────────────────┐
         │ Consolidate & Dedupe   │
         │ (merge duplicates)     │
         └─────────┬──────────────┘
                   ↓
         ┌────────────────────────┐
         │ Create Status Layers   │
         │ - Poles_Surveyed       │
         │ - Poles_Planned        │
         │ - Poles_Planted        │
         └─────────┬──────────────┘
                   ↓
         ┌────────────────────────┐
         │ Upload to QFieldCloud  │
         │ (Master Poles Project) │
         └────────────────────────┘
```

### Option B: Integrated with OES Sync

```
┌─────────────────────────────────────────────────────────┐
│              Unified Infrastructure Sync                 │
│         (OES Connections + Poles Combined)               │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴────────────┐
         │                        │
         ↓                        ↓
┌────────────────────┐   ┌────────────────────┐
│ OES Sync           │   │ Poles Sync         │
│ (existing)         │   │ (new)              │
└────────┬───────────┘   └─────────┬──────────┘
         │                         │
         └──────────┬──────────────┘
                    ↓
         ┌────────────────────────┐
         │ Upload to Same Project │
         │ - Layer: Connections   │
         │ - Layer: Poles_Survey  │
         │ - Layer: Poles_Planted │
         └────────────────────────┘
```

---

## 🔧 Technical Components

### Scripts to Create

1. **`extract_poles.py`**
   - Lists all Civil QA projects via API
   - Downloads pole layers from each project
   - Extracts pole features with attributes
   - Saves to intermediate JSON/GeoJSON

2. **`consolidate_poles.py`**
   - Reads extracted pole data
   - Deduplicates based on coordinates
   - Filters by status (optional)
   - Merges attributes intelligently
   - Outputs consolidated GeoPackage(s)

3. **`upload_poles_to_qfield.py`**
   - Creates/updates master poles project
   - Uploads consolidated layers
   - Sets layer symbology/styling
   - Manages versioning

4. **`run_poles_sync.sh`**
   - Orchestrates all steps
   - Logging and error handling
   - Environment variables for config

### Web UI Updates

**Option 1: Add to Existing OES Sync UI**
- Add checkbox: "Include Poles Sync"
- Dual progress indicators
- Combined statistics panel

**Option 2: Separate Poles UI**
- New page/tab for poles module
- Independent project selector
- Status filter checkboxes
- Dedicated sync button

---

## 📊 Data Model (Draft)

### Pole Feature Attributes

| Field Name | Type | Description | Example |
|------------|------|-------------|---------|
| `pole_id` | String | Unique identifier | "POLE-2025-001234" |
| `source_project` | String | Which Civil QA project | "Civil QA - Midrand North" |
| `status` | String | Current pole status | "planted" |
| `survey_date` | Date | When surveyed | "2025-11-20" |
| `install_date` | Date | When installed | "2025-11-23" |
| `latitude` | Float | GPS latitude | -25.998123 |
| `longitude` | Float | GPS longitude | 28.123456 |
| `height` | Float | Pole height (meters) | 8.5 |
| `material` | String | Pole material | "Wood", "Steel", "Concrete" |
| `pole_type` | String | Type/purpose | "Distribution", "Transmission" |
| `street` | String | Street location | "Main Road" |
| `suburb` | String | Suburb/area | "Midrand" |
| `contractor` | String | Who installed | "ABC Contractors" |
| `notes` | String | Additional notes | "Near intersection" |
| `photos` | String | Photo attachments | "pole_001.jpg" |
| `last_updated` | DateTime | Last modified | "2025-11-25 08:30:00" |

---

## 🎨 User Interface Mockup

### Poles Consolidation UI

```
╔═══════════════════════════════════════════════════════════╗
║         QField Poles Consolidation & Sync                 ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║  📂 Source Projects                                       ║
║  ┌─────────────────────────────────────────────────────┐ ║
║  │ ☑ Civil QA - Midrand North         (123 poles)      │ ║
║  │ ☑ Civil QA - Centurion South       (87 poles)       │ ║
║  │ ☑ Civil QA - Pretoria East         (210 poles)      │ ║
║  │ ☐ Civil QA - Johannesburg CBD      (0 poles)        │ ║
║  │                                                      │ ║
║  │ [Select All] [Deselect All] [Refresh Projects]     │ ║
║  └─────────────────────────────────────────────────────┘ ║
║                                                           ║
║  🎯 Filter by Status                                      ║
║  ┌─────────────────────────────────────────────────────┐ ║
║  │ ☑ Surveyed    ☑ Planned    ☑ Planted    ☑ Completed│ ║
║  │ ☐ All Statuses                                      │ ║
║  └─────────────────────────────────────────────────────┘ ║
║                                                           ║
║  📤 Output Configuration                                  ║
║  ┌─────────────────────────────────────────────────────┐ ║
║  │ Target Project: [Dropdown: Select Project ▼]        │ ║
║  │                                                      │ ║
║  │ ○ Create separate layers per status                 │ ║
║  │ ○ Single layer with status attribute                │ ║
║  │                                                      │ ║
║  │ ☑ Include source project name                       │ ║
║  │ ☑ Include timestamp                                 │ ║
║  │ ☐ Deduplicate poles (merge within 5m)               │ ║
║  └─────────────────────────────────────────────────────┘ ║
║                                                           ║
║  [🚀 Run Poles Sync]                                      ║
║                                                           ║
║  ─────────────────────────────────────────────────────── ║
║  📊 Last Sync Results                                     ║
║  ┌─────────────────────────────────────────────────────┐ ║
║  │ Completed: 2025-11-24 14:30:00                      │ ║
║  │                                                      │ ║
║  │ Projects scanned:     3                             │ ║
║  │ Total poles found:    420                           │ ║
║  │ Duplicates merged:    12                            │ ║
║  │ Final pole count:     408                           │ ║
║  │                                                      │ ║
║  │ By Status:                                          │ ║
║  │   Surveyed:   210                                   │ ║
║  │   Planned:    120                                   │ ║
║  │   Planted:     78                                   │ ║
║  │   Completed:    0                                   │ ║
║  └─────────────────────────────────────────────────────┘ ║
╚═══════════════════════════════════════════════════════════╝
```

---

## 🔐 Security Considerations

### Access Control
- Same authentication as OES sync module
- API token requires read access to ALL source projects
- Write access to target consolidation project

### Data Privacy
- Pole data may contain location information
- Consider if GPS coordinates need obfuscation
- Audit trail of who consolidated when

### Rate Limiting
- If scanning 10+ projects with 1000s of poles, API rate limits may apply
- Implement throttling/delays between project requests

---

## ⏱️ Implementation Phases

### Phase 1: Research & Validation (1-2 days)
- [ ] Answer clarifying questions above
- [ ] Examine actual pole data in QFieldCloud
- [ ] Document current Civil QA project structure
- [ ] Identify pole layer names and attributes
- [ ] Confirm status values used in field

### Phase 2: Core Extraction Script (2-3 days)
- [ ] Build `extract_poles.py`
- [ ] List all Civil QA projects via API
- [ ] Download pole layers
- [ ] Parse attributes
- [ ] Test with 2-3 projects
- [ ] Validate data quality

### Phase 3: Consolidation Logic (2-3 days)
- [ ] Build `consolidate_poles.py`
- [ ] Implement deduplication algorithm
- [ ] Handle status filtering
- [ ] Create output GeoPackage(s)
- [ ] Test with sample data

### Phase 4: Upload & Integration (1-2 days)
- [ ] Build `upload_poles_to_qfield.py`
- [ ] Create/update target project
- [ ] Upload consolidated layers
- [ ] Set layer styling
- [ ] Test end-to-end workflow

### Phase 5: Web UI (2-3 days)
- [ ] Design UI (standalone or integrated)
- [ ] Build frontend components
- [ ] Add API endpoints
- [ ] Implement SSE streaming
- [ ] Testing

### Phase 6: Documentation & Deployment (1 day)
- [ ] Write user documentation
- [ ] Create troubleshooting guide
- [ ] Deploy to VPS
- [ ] Training for Jaun/team

**Total Estimated Time:** 8-14 days (depending on complexity and clarifications)

---

## 🎯 Success Criteria

### Must Have
- ✅ Extract poles from multiple Civil QA projects
- ✅ Consolidate into single dataset
- ✅ Filter by pole status
- ✅ Upload to QFieldCloud as separate layers
- ✅ Web UI to trigger sync
- ✅ Real-time log streaming

### Should Have
- ✅ Deduplication of poles (merge within Xm radius)
- ✅ Timestamp and source project attribution
- ✅ Statistics dashboard
- ✅ Error handling and validation

### Nice to Have
- 🔲 History tracking of status changes
- 🔲 Email notifications on completion
- 🔲 Scheduled automatic syncs
- 🔲 Integration with OES workflow (cross-reference poles and connections)
- 🔲 Export to Excel/CSV for reporting

---

## ❓ Questions for Jaun/Team

### Critical (Need answers before starting):

1. **Pole Layer Name**: What is the exact layer name where poles are stored in Civil QA projects?
   - Example: "Poles", "Civil_Poles", "Utility_Poles", "Points"

2. **Status Field**: What is the field name for pole status, and what are ALL possible values?
   - Field name: `status`, `pole_status`, `state`?
   - Values: surveyed, planned, planted, installed, completed, other?

3. **Unique Identifier**: Is there a unique pole ID field, or should we use GPS coordinates?
   - If GPS: what tolerance for duplicates? (5m, 10m, 20m?)

4. **Output Preference**: Where should consolidated poles go?
   - A) New "Poles Master" project
   - B) Add layers to existing OES project
   - C) Other?

5. **Status Layers**: One layer per status (Poles_Surveyed, Poles_Planned) or one layer with status attribute?

### Important (Nice to know before designing):

6. **Project Naming**: Are all Civil QA projects named consistently? (e.g., "Civil QA - [Name]")

7. **File Format**: Are poles in GeoPackage (.gpkg), Shapefile (.shp), or other format?

8. **Attributes**: What other attributes exist on poles besides status?
   - height, material, contractor, install_date, photos?

9. **Update Frequency**: How often should poles sync run?
   - Manual only, daily, weekly, real-time?

10. **Integration**: Should poles sync together with OES sync (same UI) or separate?

### Optional (For future enhancements):

11. **Relationship**: Do connections (OES data) reference pole IDs? (e.g., "connection on pole #1234")

12. **Reporting**: Need Excel/CSV exports of consolidated poles for office use?

13. **Permissions**: Should different users see different projects/statuses?

---

## 📝 Next Steps

1. **Jaun/Team:** Please review this specification and answer the questions above
2. **Claude:** Based on answers, finalize technical design
3. **Jaun/Team:** Approve final specification
4. **Claude:** Begin Phase 1 implementation

---

**Prepared By:** Claude (Anthropic AI)
**For:** Velocity Fibre - QFieldCloud Infrastructure
**Date:** 2025-11-25
**Status:** Awaiting Feedback

---

## Appendix: Example Scenarios

### Scenario 1: Pole Lifecycle
```
Day 1: Field team surveys pole
  → Captured in "Civil QA - Midrand" project
  → Status: "surveyed"
  → Poles sync runs
  → Appears in "Poles_Surveyed" layer

Day 5: Office planner designs connection to pole
  → Updates status to "planned"
  → Poles sync runs
  → Moves from "Poles_Surveyed" to "Poles_Planned" layer

Day 10: Contractor installs pole
  → Field team updates status to "planted"
  → Poles sync runs
  → Moves to "Poles_Planted" layer

Day 15: QA inspection passes
  → Status updated to "completed"
  → Appears in "Poles_Completed" layer
```

### Scenario 2: Duplicate Handling
```
Same pole appears in two projects:
  - "Civil QA - Midrand North" (surveyed 2025-11-20)
  - "Civil QA - Planning Master" (planned 2025-11-22)

Consolidation logic:
  1. Detect both poles at GPS (25.998, 28.123) within 5m
  2. Merge attributes:
     - pole_id: use first encountered
     - status: use most recent ("planned")
     - source_project: concatenate "Midrand North; Planning Master"
     - dates: keep both survey_date and plan_date
  3. Output single pole feature with merged data
```

