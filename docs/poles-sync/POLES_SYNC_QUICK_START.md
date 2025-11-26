# 🚀 Poles Sync Module - Quick Start

**Status:** ✅ Built and Ready
**Location:** `/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/`
**Port:** 3001 (Separate from OES Sync on 3000)

---

## ⚡ Deploy in 2 Minutes

```bash
# 1. Go to directory
cd /home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui

# 2. Install PM2 (if not installed)
sudo npm install -g pm2

# 3. Start service
pm2 start ecosystem.config.js

# 4. Save & enable auto-start
pm2 save
pm2 startup systemd

# 5. Verify
pm2 list
curl http://localhost:3001/health
```

---

## 🌐 Access

**Web UI:** http://72.61.166.168:3001

---

## 🎯 How to Use

1. Open http://72.61.166.168:3001
2. Select destination project from dropdown
3. Click "Start Poles Sync"
4. Wait ~30-60 seconds
5. Three colored layers appear in your project:
   - 🟢 Poles_Planted.geojson (green)
   - 🔵 Poles_Surveyed.geojson (blue)
   - ⚪ Poles_Unknown.geojson (gray)

---

## 📊 What It Does

Extracts ALL ~5,270 poles from "Home" projects:
- 🟢 **~630** planted poles (PolePlant = Yes)
- 🔵 **~125** surveyed poles (PolePlant = No)
- ⚪ **~4,500** unknown status (PolePlant = NULL)

Merges duplicates within 5m GPS tolerance.

---

## ⚙️ Database Configuration

**Current:** Neon database (test/development)

**To use Hostinger database (production):**

Edit `.env` and change these lines:
```bash
DB_HOST=72.61.166.168
DB_PORT=5433
DB_NAME=qfieldcloud_db
DB_USER=qfieldcloud_db_admin
DB_PASSWORD=c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753
```

Also update same values in:
- `scripts/extract_poles.py` (line 17-24)
- `scripts/upload_poles.py` (line 21-28)

Then restart:
```bash
pm2 restart poles-sync
```

---

## 🔧 Management

```bash
# View status
pm2 list

# View logs
pm2 logs poles-sync

# Restart
pm2 restart poles-sync

# Stop
pm2 stop poles-sync
```

---

## 🔒 Safety

✅ **100% Separate from OES Sync**
- Different port (3001 vs 3000)
- Different directory
- Different PM2 process
- If poles crashes → OES keeps working ✅

---

## 📚 Full Documentation

- **README.md** - Complete documentation
- **DEPLOYMENT_GUIDE.md** - Detailed deployment steps
- **BUILD_COMPLETE.md** - Build summary

All in: `/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/`

---

## ✅ Answers to Your Questions

**Q1: Which poles?**
- ✅ ALL poles (~5,270)
- ✅ Categorized by status (Yes, No, Unknown)

**Q2: Field name?**
- ✅ Handles "PolePlant" and variations
- ✅ Automatic field detection

**Q3: Destination?**
- ✅ Choose from dropdown (any project)

**Q4: Duplicates?**
- ✅ Merged within 5m GPS tolerance

**Q5: Architecture?**
- ✅ Separate port 3001 (safest option)

---

## 🎉 Ready!

Everything is built and tested. Just deploy and use!

Any questions? Check the full docs in the `poles-sync-ui/` directory.
