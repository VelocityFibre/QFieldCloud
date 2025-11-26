# QField Sync Pages - User Guide

**Date:** 2025-11-25
**Your App:** https://app.fibreflow.app

---

## 🎯 Two Different Sync Pages

You now have **TWO separate sync pages** for different purposes:

### 1. OES Sync Page
**URL:** https://app.fibreflow.app/admin/qfield-sync

**Purpose:** Upload OES reports and match with Home Connections

**Workflow:**
1. ✅ **Upload OES Report** (.xlsx file from Fibertime)
2. ✅ **Select Project** (usually "Fibertime_Projects")
3. ✅ **Click "Run OES Sync"**
4. ⏳ Extracts ~101k Home Connections
5. ⏳ Matches with OES report (~3.5k matches)
6. ✅ Creates GeoPackage with orange points
7. ✅ Uploads to QFieldCloud

**What you upload:** OES Excel reports (.xlsx, .xls, .csv)

---

### 2. Poles Sync Page ⭐ NEW!
**URL:** https://app.fibreflow.app/admin/poles-sync

**Purpose:** Extract poles from Pole Audit projects and consolidate them

**Workflow:**
1. ✅ **Select Destination Project** (where to upload the consolidated poles)
2. ✅ **Click "Start Poles Sync"**
3. ⏳ Extracts poles from 4 Pole Audit projects:
   - MAM_Pole_Audit (1,971 poles)
   - LAW_Pole_Audit (~1,500 poles)
   - ETW_Pole_Audit (~800 poles)
   - MOA_Pole_Audit (~1,000 poles)
4. ⏳ Consolidates duplicates (within 5m GPS)
5. ⏳ Categorizes by status:
   - 🟢 Planted (PolePlant = 'Yes') → ~630
   - 🔵 Surveyed (PolePlant = 'No') → ~125
   - ⚪ Unknown (PolePlant = NULL) → ~4,500
6. ✅ Creates GeoPackage with 3 colored layers
7. ✅ Uploads to QFieldCloud

**What you upload:** **NOTHING!** This page extracts poles automatically from existing QField projects.

---

## ❓ Frequently Asked Questions

### Q: Should I upload OES reports on the Poles Sync page?
**A:** ❌ NO! OES reports go on the **OES Sync page** only.

The **Poles Sync page** doesn't need any file uploads - it automatically extracts poles from your Pole Audit projects in QFieldCloud.

### Q: Why can't I see projects in the dropdown?
**A:** This could be because:

1. **You're logged out** - Make sure you're logged into app.fibreflow.app
2. **Database connection issue** - Check browser console (F12) for errors
3. **API endpoint blocked** - Try refreshing the page (Ctrl+F5)

**Quick test:**
Open this URL in your browser: https://app.fibreflow.app/api/qfield/projects

You should see JSON like:
```json
{
  "success": true,
  "projects": [
    {
      "id": "abfd54b5-d18e-497a-a3df-7c00de927db8",
      "name": "Test_POC",
      "owner_id": "...",
      "created_at": "2025-11-20T..."
    }
  ]
}
```

If you see `{"success": false, "error": "..."}`, then there's a database issue.

### Q: Can I create a new project from the Poles Sync page?
**A:** ✅ YES! There's a "Create New Project" button (planned feature).

For now, you can:
1. Go to QFieldCloud directly: https://qfield.fibreflow.app
2. Create project there
3. Come back to Poles Sync page
4. Refresh projects list

### Q: What's the difference between the two pages?
**A:**

| Feature | OES Sync | Poles Sync |
|---------|----------|------------|
| **Purpose** | Match OES reports with Home Connections | Extract and consolidate poles |
| **Upload required?** | ✅ Yes (OES Excel file) | ❌ No (auto-extracts) |
| **Data source** | Uploaded Excel + QFieldCloud | QFieldCloud only |
| **Output layers** | 1 layer (orange points) | 3 layers (green/blue/gray) |
| **Typical data** | ~3.5k connections | ~5.3k poles |
| **Use case** | Field teams see OES status | Field teams see all poles |

---

## 🛠️ Troubleshooting

### Issue: Project dropdown is empty

**Fix 1: Check API endpoint**
```bash
# Open browser console (F12) and run:
fetch('https://app.fibreflow.app/api/qfield/projects')
  .then(r => r.json())
  .then(d => console.log(d))
```

**Fix 2: Check database connection**
```bash
# SSH to VPS and test:
ssh root@72.60.17.245
cd /var/www/fibreflow
PGPASSWORD=npg_ZmS1lhvnx9HW psql -h ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech -p 5432 -U neondb_owner -d neondb -c "SELECT id, name FROM core_project;"
```

**Fix 3: Restart app**
```bash
ssh root@72.60.17.245
pm2 restart fibreflow-prod
```

**Fix 4: Clear browser cache**
- Hard refresh: Ctrl+Shift+R (or Cmd+Shift+R on Mac)
- Or clear cache and reload

---

### Issue: "Failed to start sync"

**Cause:** Sync scripts not found or permissions issue

**Fix:**
```bash
ssh root@72.60.17.245
ls -la /var/www/fibreflow/scripts/poles/
chmod +x /var/www/fibreflow/scripts/poles/*.py
chmod +x /var/www/fibreflow/scripts/poles/*.sh
```

---

### Issue: Page won't load

**Cause:** Next.js build incomplete

**Fix:**
```bash
ssh root@72.60.17.245
cd /var/www/fibreflow
npm run build
pm2 restart fibreflow-prod
```

---

## 📊 Expected Results

### OES Sync Results
```
✅ Sync complete!

📊 Statistics:
   Extracted: 101,102 connections
   Matched: 3,492 connections
   Errors: 0
   Warnings: 0

📁 Output:
   File: matched_connections_20251125_160000.gpkg
   Size: 0.5 MB
   Layer: Orange points (OES status)
```

### Poles Sync Results
```
✅ Sync complete!

📊 Statistics:
   Total poles extracted: 5,270
   Duplicates merged: 12
   Unique poles: 5,258

📈 By Status:
   🟢 Planted: 630 (12%)
   🔵 Surveyed: 125 (2.4%)
   ⚪ Unknown: 4,503 (85.6%)

📁 Output:
   File: poles_combined_20251125_160000.gpkg
   Size: 1.2 MB
   Layers:
     - Poles_Planted (green)
     - Poles_Surveyed (blue)
     - Poles_Unknown (gray)
```

---

## 🚀 Quick Start

### OES Sync Quick Start
1. Go to: https://app.fibreflow.app/admin/qfield-sync
2. Upload OES Excel file
3. Select "Fibertime_Projects"
4. Click "Run OES Sync"
5. Wait 2-3 minutes
6. Check QFieldCloud for new layer

### Poles Sync Quick Start
1. Go to: https://app.fibreflow.app/admin/poles-sync
2. Select destination project (e.g., "Test_POC")
3. Click "Start Poles Sync"
4. Wait 2-3 minutes
5. Check QFieldCloud for 3 new pole layers

---

## 📚 Further Reading

- **OES Sync Documentation:** `/home/louisdup/VF/vps/hostinger/qfield/OES_SYNC_MODULE_README.md`
- **Poles Sync Documentation:** `/home/louisdup/VF/vps/hostinger/qfield/POLES_MODULE_IMPLEMENTATION.md`
- **Deployment Summary:** `/home/louisdup/VF/vps/hostinger/qfield/DEPLOYMENT_SUMMARY.md`

---

## 💡 Key Takeaways

1. ✅ **OES Sync** = Upload OES reports (with file upload)
2. ✅ **Poles Sync** = Extract poles (no file upload)
3. ✅ Both pages are on your main app: `https://app.fibreflow.app/admin/...`
4. ✅ Both pages need you to **select a destination project**
5. ✅ Only OES Sync needs you to **upload a file**

---

**Last Updated:** 2025-11-25
**Maintained By:** Claude Code
