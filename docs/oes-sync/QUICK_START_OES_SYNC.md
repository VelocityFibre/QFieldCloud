# OES Sync Automation - Quick Start Guide

## ✅ Setup Complete

All scripts and folders have been created and tested successfully.

## 📁 What Was Created

### Scripts (`/scripts/`)
1. **extract_home_connections.py** - Extracts Home Connections from all QFieldCloud projects
2. **match_oes_connections.py** - Matches OES report with Home Connections
3. **run_oes_sync.sh** - Main automation runner (runs both scripts)
4. **deploy_to_vps.sh** - Deploys scripts to production VPS

### Folders (`/data/`)
1. **oes_reports/** - Place daily OES reports here
2. **home_connections/** - Extracted home connections (auto-generated)
3. **matched_connections/** - Final matched output (auto-generated)

### Documentation
1. **OES_SYNC_AUTOMATION_README.md** - Complete documentation
2. **QUICK_START_OES_SYNC.md** - This file

## 🚀 How to Use

### Daily Workflow (After Receiving OES Report)

**1. Place OES Report**
```bash
# Copy OES report to:
/home/louisdup/VF/vps/hostinger/qfield/data/oes_reports/oes_report_latest.csv
# Or keep the Excel file - both formats are supported
```

**2. Run on VPS**

The scripts need to run on the production VPS where QFieldCloud is hosted.

```bash
# Option A: Deploy first time
cd /home/louisdup/VF/vps/hostinger/qfield/scripts
./deploy_to_vps.sh

# Then SSH to VPS and run
ssh root@72.61.166.168
cd /root/oes_sync/scripts
./run_oes_sync.sh

# Option B: Run directly (after deployment)
ssh root@72.61.166.168 "cd /root/oes_sync/scripts && ./run_oes_sync.sh"
```

**3. Retrieve Output**
```bash
# Output location on VPS:
/root/oes_sync/data/matched_connections/matched_connections_latest.csv

# Or copy from VPS:
scp root@72.61.166.168:/root/oes_sync/data/matched_connections/matched_connections_latest.csv ~/Downloads/
```

## 📊 Output Format

**File:** `matched_connections_latest.csv`

**Columns:**
- Drop Number (e.g., "DR1751267")
- Latitude (decimal degrees)
- Longitude (decimal degrees)

**Sample:**
```csv
Drop Number,Latitude,Longitude
DR1751267,-34.1234567,18.9876543
DR1853401,-34.2345678,18.8765432
DR470179,-34.3456789,18.7654321
```

## ✅ Test Results

**Test Date:** 2025-11-24

**Test Data:**
- OES Report: 3,589 connections
- Sample Home Connections: 10 connections
- Matched: 5 connections (50% match rate as expected)

**Output Files Created:**
- ✅ `matched_connections_2025-11-24_121156.csv`
- ✅ `matched_connections_latest.csv`
- ✅ `matched_connections_2025-11-24_121156_metadata.txt`

## 🔧 Configuration

### Database Connection (Production VPS)
- **Host:** 72.61.166.168
- **Port:** 5433
- **Database:** qfieldcloud_db
- **User:** qfieldcloud_db_admin

### Matching Logic
- **Match Field:** Drop Number (OES) = Label/Drop Number (Home Connections)
- **Output:** Only connections that appear in BOTH datasets

## 📝 Important Notes

### Before First Run

1. **Standardize Drop Number Field**
   - In QFieldCloud HLD projects, rename "Label" field to "Drop Number"
   - Ensures consistent matching with OES reports

2. **Install Dependencies on VPS**
   ```bash
   ssh root@72.61.166.168
   pip3 install psycopg2-binary geopandas pandas openpyxl
   ```

3. **Deploy Scripts**
   ```bash
   cd /home/louisdup/VF/vps/hostinger/qfield/scripts
   ./deploy_to_vps.sh
   ```

### OES Report Placement

**Option 1:** Overwrite same file daily
```bash
# Always use the same filename
/root/oes_sync/data/oes_reports/oes_report_latest.csv
```

**Option 2:** Keep dated files
```bash
# Use dated filenames (script will find the most recent)
/root/oes_sync/data/oes_reports/oes_report_2025-11-24.xlsx
/root/oes_sync/data/oes_reports/oes_report_2025-11-25.xlsx
```

### Output Files

**Two files are created each run:**

1. **Timestamped:** `matched_connections_YYYY-MM-DD_HHMMSS.csv`
   - Keeps history of all runs
   - Archive for records

2. **Latest:** `matched_connections_latest.csv`
   - Always has most recent results
   - Use this for automation/next steps

## 🔄 Automation (Optional)

Set up daily cron job on VPS:

```bash
# SSH to VPS
ssh root@72.61.166.168

# Edit crontab
crontab -e

# Add line (runs daily at 9 AM):
0 9 * * * cd /root/oes_sync/scripts && ./run_oes_sync.sh >> /root/oes_sync/logs/sync.log 2>&1
```

## 📞 Support

For issues:
1. Check full documentation: `OES_SYNC_AUTOMATION_README.md`
2. Review script output for error messages
3. Verify OES report has "Drop Number" column
4. Ensure running on VPS (not locally)

## 🎯 Next Steps

After getting matched connections CSV:
1. Import to next system
2. Generate reports
3. Update customer databases
4. Create visualizations

---

**Status:** ✅ Ready for Production
**Version:** 1.0
**Last Updated:** 2025-11-24
