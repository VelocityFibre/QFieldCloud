# QFieldCloud Backup System Documentation

## Overview

Complete offsite backup system for QFieldCloud using Backblaze B2 cloud storage.

**Status:** ✅ Fully operational
**Setup Date:** 2025-10-28
**Last Test:** 2025-10-29 (Successful)

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│ VPS (srv1083126.hstgr.cloud)                    │
│                                                  │
│  ┌──────────────┐    ┌──────────────┐           │
│  │ PostgreSQL DB│───▶│ Local Backup │           │
│  └──────────────┘    │ /opt/qfield  │           │
│                      │ cloud/backups│           │
│  ┌──────────────┐    └──────┬───────┘           │
│  │ MinIO Storage│───────────┘                   │
│  └──────────────┘            │                  │
│                              │ rclone sync      │
│  ┌──────────────┐            │                  │
│  │   .env files │────────────┘                  │
│  └──────────────┘                               │
└─────────────────────────────┬───────────────────┘
                              │
                              ▼
                   ┌──────────────────────┐
                   │   Backblaze B2       │
                   │   Cloud Storage      │
                   │                      │
                   │  Bucket: qfieldcloud │
                   │  -backups-velocity   │
                   │  fibre               │
                   │                      │
                   │  ✓ Encrypted at rest │
                   │  ✓ Private access    │
                   │  ✓ Versioned         │
                   └──────────────────────┘
```

---

## What Gets Backed Up

### 1. PostgreSQL Database
- **Database:** qfieldcloud_db
- **Size:** ~180 KB (current)
- **Format:** Compressed SQL dump (.sql.gz)
- **Contains:** Users, projects, permissions, metadata

### 2. MinIO Storage
- **Bucket:** qfieldcloud-prod
- **Size:** ~4 KB (current)
- **Format:** Compressed tar archive (.tar.gz)
- **Contains:** Project files, uploaded GIS data, attachments

### 3. Configuration Files
- **Files:** .env, nginx configs, certificates
- **Size:** ~14 KB
- **Format:** Compressed tar archive (.tar.gz)
- **Contains:** Environment variables, secrets, server configs

---

## Backup Schedule

### Automated Daily Backups
- **Time:** 2:00 AM UTC (4:00 AM SAST) daily
- **Cron Job:** `0 2 * * * /opt/qfieldcloud/backup.sh`
- **Retention:** 7 days local, unlimited on B2

### Backup Process
1. **Local backup** to `/opt/qfieldcloud/backups/`
2. **Sync to Backblaze B2** via rclone
3. **Cleanup** old local backups (>7 days)
4. **Log** results to `/var/log/qfieldcloud_backup.log`

---

## Backblaze B2 Configuration

### Bucket Details
- **Name:** qfieldcloud-backups-velocityfibre
- **Bucket ID:** bfecce10591c25b396ab0017
- **Region:** EU Central (eu-central-003)
- **Endpoint:** s3.eu-central-003.backblazeb2.com
- **Privacy:** Private
- **Encryption:** Enabled (SSE-B2)
- **Object Lock:** Disabled

### API Credentials
- **Key ID:** fce09c536b07
- **Key Name:** Master Application Key
- **Stored in:** `/root/.config/rclone/rclone.conf` (VPS)
- **Local backup:** `/home/louisdup/VF/vps/hostinger/qfield/config/backblaze_credentials.txt`

### Access
- **Web Console:** https://secure.backblaze.com/b2_buckets.htm
- **Bucket URL:** https://secure.backblaze.com/b2_bucket_detail.htm?bucketId=bfecce10591c25b396ab0017

---

## Current Backup Status

**Last Successful Backup:** 2025-10-29 06:37:45 UTC

**Files in B2:**
```
configs_20251028_141039.tar.gz     14 KB
configs_20251029_020001.tar.gz     14 KB
configs_20251029_063745.tar.gz     14 KB
minio_data_20251028_141039.tar.gz  131 bytes
minio_data_20251029_020001.tar.gz  131 bytes
minio_data_20251029_063745.tar.gz  131 bytes
qfieldcloud_db_20251028_141039.sql.gz  161 KB
qfieldcloud_db_20251029_020001.sql.gz  173 KB
qfieldcloud_db_20251029_063745.sql.gz  177 KB
```

**Total B2 Storage Used:** ~551 KB
**Estimated Monthly Cost:** $0.00 (within free tier)

---

## Manual Operations

### Run Backup Manually
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
bash backup.sh
```

### List Backups in B2
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
rclone ls backblaze:qfieldcloud-backups-velocityfibre
```

### Download Specific Backup
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
rclone copy backblaze:qfieldcloud-backups-velocityfibre/qfieldcloud_db_YYYYMMDD_HHMMSS.sql.gz /tmp/
```

### List Local Backups
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
ls -lh /opt/qfieldcloud/backups/
```

---

## Restore Procedures

### Full Database Restore

```bash
# 1. Download backup from B2
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
rclone copy backblaze:qfieldcloud-backups-velocityfibre/qfieldcloud_db_YYYYMMDD_HHMMSS.sql.gz /tmp/

# 2. Stop the application
cd /opt/qfieldcloud
docker compose stop app worker_wrapper

# 3. Restore database
gunzip /tmp/qfieldcloud_db_YYYYMMDD_HHMMSS.sql.gz
docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db < /tmp/qfieldcloud_db_YYYYMMDD_HHMMSS.sql

# 4. Restart application
docker compose start app worker_wrapper

# 5. Verify
docker compose ps
```

### Restore MinIO Data

```bash
# 1. Download backup
rclone copy backblaze:qfieldcloud-backups-velocityfibre/minio_data_YYYYMMDD_HHMMSS.tar.gz /tmp/

# 2. Stop MinIO
docker compose stop minio

# 3. Extract backup
tar xzf /tmp/minio_data_YYYYMMDD_HHMMSS.tar.gz -C /

# 4. Restart MinIO
docker compose start minio
```

### Restore Configuration

```bash
# 1. Download configs
rclone copy backblaze:qfieldcloud-backups-velocityfibre/configs_YYYYMMDD_HHMMSS.tar.gz /tmp/

# 2. Extract (will restore to /opt/qfieldcloud/)
tar xzf /tmp/configs_YYYYMMDD_HHMMSS.tar.gz -C /

# 3. Restart all services
cd /opt/qfieldcloud
docker compose down
docker compose up -d
```

---

## Disaster Recovery

### Complete Server Loss

**Prerequisites:**
- Backblaze B2 credentials (saved locally)
- SSH key for new VPS
- This documentation

**Steps:**

1. **Provision new VPS**
   - Same specs or better (2 CPU, 8GB RAM, 100GB disk)
   - Ubuntu 24.04 LTS

2. **Install Docker & Docker Compose**
   ```bash
   curl -fsSL https://get.docker.com | sh
   ```

3. **Clone QFieldCloud**
   ```bash
   git clone https://github.com/opengisch/qfieldcloud.git /opt/qfieldcloud
   cd /opt/qfieldcloud
   ```

4. **Install rclone**
   ```bash
   curl https://rclone.org/install.sh | bash
   ```

5. **Configure rclone with saved credentials**
   ```bash
   mkdir -p /root/.config/rclone
   cat > /root/.config/rclone/rclone.conf << 'EOF'
   [backblaze]
   type = b2
   account = fce09c536b07
   key = 003c7a9e93400d8424625c7a8ceecd458e103cf1c6
   EOF
   ```

6. **Download latest backups**
   ```bash
   mkdir -p /opt/qfieldcloud/backups
   rclone sync backblaze:qfieldcloud-backups-velocityfibre /opt/qfieldcloud/backups
   ```

7. **Restore configuration**
   ```bash
   cd /opt/qfieldcloud/backups
   LATEST_CONFIG=$(ls -t configs_*.tar.gz | head -1)
   tar xzf $LATEST_CONFIG -C /
   ```

8. **Start QFieldCloud**
   ```bash
   cd /opt/qfieldcloud
   docker compose up -d
   ```

9. **Restore database**
   ```bash
   cd /opt/qfieldcloud/backups
   LATEST_DB=$(ls -t qfieldcloud_db_*.sql.gz | head -1)
   gunzip -c $LATEST_DB | docker compose exec -T db psql -U qfieldcloud_db_admin -d qfieldcloud_db
   ```

10. **Restore MinIO data**
    ```bash
    LATEST_MINIO=$(ls -t minio_data_*.tar.gz | head -1)
    tar xzf $LATEST_MINIO -C /
    docker compose restart minio
    ```

11. **Update DNS** to point to new server IP

**Estimated Recovery Time:** 30-60 minutes

---

## Monitoring

### Check Backup Status
```bash
# View backup log
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
tail -f /var/log/qfieldcloud_backup.log

# Check cron job
crontab -l

# Check last backup time
ls -lth /opt/qfieldcloud/backups/ | head -5
```

### Verify B2 Connection
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
rclone lsd backblaze:
```

### Test Restore (Non-destructive)
```bash
# Download and verify backup can be extracted
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
rclone copy backblaze:qfieldcloud-backups-velocityfibre/qfieldcloud_db_$(date +%Y%m%d)*.sql.gz /tmp/test/
gunzip -t /tmp/test/*.sql.gz && echo "✓ Backup is valid" || echo "✗ Backup is corrupted"
rm -rf /tmp/test
```

---

## Cost Analysis

### Current Usage (2 projects, 7 users)
- **Storage:** 551 KB
- **Monthly Cost:** $0.00 (free tier)
- **Annual Cost:** $0.00

### Projected Costs

| Projects | DB Size | MinIO Size | Total Backups | Monthly Cost | Annual Cost |
|----------|---------|------------|---------------|--------------|-------------|
| 10       | 2 MB    | 50 MB      | 350 MB        | $0.002       | $0.02       |
| 50       | 10 MB   | 500 MB     | 3.5 GB        | $0.02        | $0.24       |
| 200      | 50 MB   | 5 GB       | 35 GB         | $0.18        | $2.16       |
| 1000     | 200 MB  | 50 GB      | 350 GB        | $1.75        | $21.00      |

**Pricing:** $0.005 per GB/month storage + $0.01 per GB download (only during restore)

---

## Security

### Encryption
- ✅ **At Rest:** Backblaze SSE-B2 encryption enabled
- ✅ **In Transit:** TLS/HTTPS for all transfers
- ✅ **Private Access:** Bucket is private, requires API credentials

### Access Control
- 🔒 **Master Key:** Stored on VPS (`/root/.config/rclone/rclone.conf`)
- 🔒 **Local Backup:** Credentials saved to `/home/louisdup/VF/vps/hostinger/qfield/config/backblaze_credentials.txt`
- ⚠️ **Recommendation:** Create a restricted application key (read/write to bucket only)

### Best Practices
1. ✅ Backups are encrypted at rest
2. ✅ Backups are offsite (different datacenter than VPS)
3. ✅ Automated daily backups
4. ✅ Tested restore procedure
5. ⚠️ Consider: Enable MFA on Backblaze account
6. ⚠️ Consider: Create restricted API key instead of Master key

---

## Troubleshooting

### Backup Script Fails
```bash
# Check logs
tail -50 /var/log/qfieldcloud_backup.log

# Test rclone connection
rclone lsd backblaze:

# Test manually
cd /opt/qfieldcloud && bash backup.sh
```

### rclone Connection Issues
```bash
# Verify config
cat /root/.config/rclone/rclone.conf

# Test auth
rclone lsd backblaze:

# Regenerate config if needed (use saved credentials)
rclone config
```

### Backups Not Running
```bash
# Check cron
crontab -l

# Check if cron is running
systemctl status cron

# Re-add cron job
(crontab -l 2>/dev/null; echo "0 2 * * * /opt/qfieldcloud/backup.sh >> /var/log/qfieldcloud_backup.log 2>&1") | crontab -
```

### Out of B2 Storage (Unlikely)
```bash
# Delete old backups (keep last 30 days)
rclone delete backblaze:qfieldcloud-backups-velocityfibre --min-age 30d

# Or clean specific files
rclone delete backblaze:qfieldcloud-backups-velocityfibre/qfieldcloud_db_20251001_*.sql.gz
```

---

## Maintenance

### Monthly Tasks
- [ ] Verify backups are running (check log)
- [ ] Check B2 storage usage and costs
- [ ] Test restore procedure (quarterly)

### Quarterly Tasks
- [ ] Review backup retention policy
- [ ] Test full disaster recovery procedure
- [ ] Review and rotate API keys

### Annual Tasks
- [ ] Review backup strategy
- [ ] Consider upgrading to paid B2 plan if needed
- [ ] Audit security settings

---

## Contact & Support

### Backblaze Support
- **Website:** https://www.backblaze.com/help.html
- **Email:** help@backblaze.com
- **Documentation:** https://www.backblaze.com/b2/docs/

### rclone Documentation
- **Website:** https://rclone.org/
- **B2 Guide:** https://rclone.org/b2/
- **Forum:** https://forum.rclone.org/

---

## Change Log

| Date       | Change                                  | By    |
|------------|-----------------------------------------|-------|
| 2025-10-28 | Initial backup system created (local)   | Claude|
| 2025-10-29 | Added Backblaze B2 offsite backup       | Claude|
| 2025-10-29 | Tested backup and restore procedures    | Claude|

---

**Last Updated:** 2025-10-29
**Document Version:** 1.0
**Status:** ✅ Production Ready
