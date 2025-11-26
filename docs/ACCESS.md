# QFieldCloud Access Information

## VPS Server Details

**Provider:** Hostinger VPS
**Hostname:** srv1083126.hstgr.cloud
**IPv4:** 72.61.166.168
**IPv6:** 2a02:4780:28:51a9::1
**OS:** Ubuntu 24.04 LTS (Noble)

---

## SSH Access

**SSH Key Location:** `~/.ssh/qfield_vps`
**Public Key:** `~/.ssh/qfield_vps.pub`

**Connect to VPS:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

**Alternative using hostname:**
```bash
ssh -i ~/.ssh/qfield_vps root@srv1083126.hstgr.cloud
```

---

## QFieldCloud Web Access

**Main URL:** https://srv1083126.hstgr.cloud
**Admin Panel:** https://srv1083126.hstgr.cloud/admin/
**API Endpoint:** https://srv1083126.hstgr.cloud/api/v1/

**SSL Certificate:** Let's Encrypt (valid, trusted certificate - no warnings)

---

## User Accounts

### Admin / Superuser (You)
- **Username:** admin
- **Password:** velo2025
- **Email:** admin@velocityfibre.co.za
- **Access Level:** Full superuser/admin access

### Hein (Admin)
- **Username:** Hein
- **Password:** velo2025
- **Email:** hein@velocityfibre.co.za
- **Access Level:** Full superuser/admin access

### Jaun (Admin)
- **Username:** Jaun
- **Password:** velo2025
- **Email:** jaun@velocityfibre.co.za
- **Access Level:** Full superuser/admin access

### Wian (Admin)
- **Username:** Wian
- **Password:** wianwian1
- **Email:** wian@gameplanfibre.com
- **Access Level:** Full superuser/admin access

### louisdup (Admin)
- **Username:** louisdup
- **Password:** velo2025
- **Email:** louisrdup@gmail.com
- **Access Level:** Full superuser/admin access

---

## QField Mobile App Configuration

1. Open QField app
2. Go to Settings → Cloud
3. Add Server: `https://srv1083126.hstgr.cloud`
4. Username: (any of the above usernames)
5. Password: Your assigned password

---

## QGIS QFieldSync Plugin Configuration

1. Open QGIS
2. Plugins → QFieldSync
3. Settings → Add Connection
4. **Server URL:** `https://srv1083126.hstgr.cloud`
5. **Username:** (any of the above usernames)
6. **Password:** Your assigned password
7. Test Connection

---

## Service Ports

### Externally Accessible:
- **80** - HTTP (redirects to HTTPS)
- **443** - HTTPS (nginx)
- **5433** - PostgreSQL (main database)
- **8009** - MinIO API (S3-compatible storage)
- **8010** - MinIO Browser Console

### Internal Only:
- **8000** - Django app (gunicorn)
- **11211** - Memcached
- **5432** - PostgreSQL (geodb)

---

## API Authentication

### Get Authentication Token:
```bash
curl -k -X POST https://srv1083126.hstgr.cloud/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"velo2025"}'
```

**Response:**
```json
{
  "token": "YOUR_AUTH_TOKEN",
  "expires_at": "2025-11-23T...",
  "username": "admin",
  "email": "admin@velocityfibre.co.za"
}
```

### Use Token in API Requests:
```bash
curl -k -H "Authorization: Token YOUR_AUTH_TOKEN" \
  https://srv1083126.hstgr.cloud/api/v1/projects/
```

---

## Backblaze B2 Cloud Backup Access

**Purpose:** Automated offsite backups (daily at 2 AM UTC)

### Bucket Information
- **Bucket Name:** qfieldcloud-backups-velocityfibre
- **Bucket ID:** bfecce10591c25b396ab0017
- **Region:** EU Central (eu-central-003)
- **Endpoint:** s3.eu-central-003.backblazeb2.com
- **Encryption:** Enabled (SSE-B2)
- **Privacy:** Private

### API Credentials
- **Key ID:** fce09c536b07
- **Key Name:** Master Application Key
- **Application Key:** 003c7a9e93400d8424625c7a8ceecd458e103cf1c6

### Access URLs
- **Web Console:** https://secure.backblaze.com/b2_buckets.htm
- **Bucket Detail:** https://secure.backblaze.com/b2_bucket_detail.htm?bucketId=bfecce10591c25b396ab0017

### Quick Commands
```bash
# List backups in B2
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "rclone ls backblaze:qfieldcloud-backups-velocityfibre"

# Run manual backup
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "/opt/qfieldcloud/backup.sh"

# Download specific backup
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "rclone copy backblaze:qfieldcloud-backups-velocityfibre/qfieldcloud_db_YYYYMMDD_HHMMSS.sql.gz /tmp/"
```

**Full backup documentation:** See `BACKUP_SYSTEM.md`

---

## Important File Locations on VPS

```
/opt/qfieldcloud/                          # QFieldCloud installation
├── .env                                    # Environment configuration
├── docker-compose.yml                      # Main compose file
├── docker-compose.override.prod.yml        # Production overrides
├── backup.sh                               # Automated backup script
├── backups/                                # Local backups (7 days retention)
├── conf/
│   └── nginx/
│       ├── certs/                          # Let's Encrypt certificates
│       └── config.d/
│           └── staticfiles.conf            # Static files config
└── docker-app/
    └── qfieldcloud/
        └── settings.py                     # Django settings
```

---

## Backup SSH Key

**Location:** `~/.ssh/qfield_vps`

**Backup command:**
```bash
# Backup private key (KEEP SECURE!)
cp ~/.ssh/qfield_vps ~/VF/vps/hostinger/qfield/config/qfield_vps.key
chmod 600 ~/VF/vps/hostinger/qfield/config/qfield_vps.key

# Backup public key
cp ~/.ssh/qfield_vps.pub ~/VF/vps/hostinger/qfield/config/qfield_vps.pub
```

**Restore from backup:**
```bash
cp ~/VF/vps/hostinger/qfield/config/qfield_vps.key ~/.ssh/qfield_vps
chmod 600 ~/.ssh/qfield_vps
```

---

## Quick Health Check

```bash
# Check if services are running
ssh -i ~/.ssh/qfield_vps root@72.61.166.168 "cd /opt/qfieldcloud && docker compose ps"

# Check API status
curl -k https://srv1083126.hstgr.cloud/api/v1/status/

# Expected response:
# {"database":"ok","storage":"ok",...}
```

---

## Security Notes

1. **SSH Key:** Keep `~/.ssh/qfield_vps` secure and backed up
2. **Passwords:** Default password is `velo2025` - change after first login
3. **SSL:** Using Let's Encrypt trusted certificate (valid, no warnings)
4. **Firewall:** Hostinger VPS firewall allows ports 22, 80, 443, 5433, 8009-8010
5. **Superuser Access:** All users (admin, Hein, Jaun, Wian, louisdup) have full access
6. **Backups:** Automated daily offsite backups to Backblaze B2 (encrypted at rest)

---

## Emergency Access

If SSH key is lost:

1. **Via Hostinger Panel:**
   - Login to Hostinger VPS control panel
   - Use "Terminal" feature (web-based console)
   - Add new SSH key to `/root/.ssh/authorized_keys`

2. **Via VNC/Console:**
   - Access VPS console through Hostinger panel
   - Login with root credentials
   - Add new SSH key

---

## Change Password

**For web/admin access:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose exec app python manage.py shell << 'PYEOF'
from django.contrib.auth import get_user_model
User = get_user_model()
u = User.objects.get(username='admin')  # or 'Hein' or 'Jaun'
u.set_password('new_password_here')
u.save()
print('Password changed!')
PYEOF
```

---

## Monitoring

**View live logs:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
cd /opt/qfieldcloud
docker compose logs -f app
```

**Check resource usage:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
docker stats
```

**Check backup status:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
tail -50 /var/log/qfieldcloud_backup.log
```

**View offsite backups:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
rclone ls backblaze:qfieldcloud-backups-velocityfibre
```
