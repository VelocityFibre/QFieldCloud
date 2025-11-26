# QFieldCloud Deployment Status

**Last Updated:** October 31, 2025
**Status:** ✅ Fully Operational
**Custom Domain:** ✅ Active

---

## Access URLs

### Primary (Custom Domain)
```
https://qfield.fibreflow.app
```

### Legacy (Direct Server)
```
https://srv1083126.hstgr.cloud
```

**Admin Panel:**
```
https://qfield.fibreflow.app/admin/
```

> **Note:** Both URLs work with valid SSL certificates. Users can use either URL.

---

## System Health Check

Last verified: October 31, 2025 at 16:15 UTC

| Component | Status | Details |
|-----------|--------|---------|
| DNS Resolution | ✅ OK | qfield.fibreflow.app → 72.61.166.168 |
| SSL Certificate | ✅ OK | Valid until January 29, 2026 |
| Primary Domain | ✅ OK | https://qfield.fibreflow.app |
| Legacy Domain | ✅ OK | https://srv1083126.hstgr.cloud |
| Admin Panel | ✅ OK | Login page accessible |
| API Endpoints | ✅ OK | /api/v1/status/ responding |
| Database | ✅ OK | PostgreSQL + PostGIS |
| Storage | ✅ OK | MinIO S3-compatible |

---

## User Credentials

### Superusers
- **admin** - Password: `velo2025`
- **Hein** - Password: `velo2025`
- **Jaun** - Password: `velo2025`

### Regular Users
- **Wian** - Password: `velo2025`
- **louisdup** - Password: `velo2025`

---

## Connection Instructions

### QField Mobile App

1. **Open QField app**
2. Navigate to **Settings** → **Cloud** → **Servers**
3. **Edit existing** or **Add new server:**
   - **Server URL:** `https://qfield.fibreflow.app`
   - **Username:** Your username (e.g., `Jaun`)
   - **Password:** `velo2025`
4. **Save** and **Sync**

### QGIS QFieldSync Plugin

1. **Open QGIS**
2. Navigate to **QFieldSync** → **Settings** → **Connections**
3. **Edit existing connection** or **Add new:**
   - **Name:** QFieldCloud (or custom name)
   - **URL:** `https://qfield.fibreflow.app`
   - **Username:** Your username
   - **Password:** `velo2025`
4. **Test Connection** and **Save**

---

## Migration Notes

### Existing Users

**No action required!** Both old and new URLs work:
- Old: `https://srv1083126.hstgr.cloud` ✅ Still works
- New: `https://qfield.fibreflow.app` ✅ Recommended

### Recommended Update

For cleaner branding, update your connections to use the new domain:
```
https://qfield.fibreflow.app
```

**Benefits:**
- Branded domain (fibreflow.app)
- Easier to remember
- Professional appearance
- Same SSL security

---

## Technical Details

### SSL Certificates

**Certificate Type:** Let's Encrypt
**Domains Covered:**
- qfield.fibreflow.app
- srv1083126.hstgr.cloud

**Expires:** January 29, 2026
**Auto-Renewal:** ✅ Enabled (certbot systemd timer)

### DNS Configuration

**Type:** CNAME
**Record:** `qfield.fibreflow.app` → `srv1083126.hstgr.cloud`
**TTL:** 3601 seconds
**Provider:** xneelo

### Server Configuration

**Primary Host:** qfield.fibreflow.app
**Allowed Hosts:** qfield.fibreflow.app, srv1083126.hstgr.cloud, 72.61.166.168, app
**Web Server:** nginx (in Docker)
**Application:** Django/Gunicorn
**Database:** PostgreSQL 13 + PostGIS
**Storage:** MinIO (S3-compatible)

---

## Troubleshooting

### Cannot Connect to New URL

**Issue:** Users can't connect to `qfield.fibreflow.app`

**Solutions:**
1. Check DNS propagation: `dig qfield.fibreflow.app`
2. Try old URL temporarily: `https://srv1083126.hstgr.cloud`
3. Clear app cache and retry
4. Check internet connection

### SSL Certificate Error

**Issue:** Browser/app shows SSL certificate error

**Solutions:**
1. Verify certificate is valid:
   ```bash
   curl -I https://qfield.fibreflow.app
   ```
2. Check certificate expiry date (should be Jan 29, 2026)
3. Old devices may need to update system certificates

### Login Failed

**Issue:** Cannot log in with credentials

**Solutions:**
1. Verify username is correct (case-sensitive)
2. Default password is `velo2025`
3. Check if admin panel is accessible: https://qfield.fibreflow.app/admin/
4. Contact admin to reset password

---

## Monitoring

### Check System Status

```bash
# Check API status
curl https://qfield.fibreflow.app/api/v1/status/

# Expected response:
# {"database":"ok","storage":"ok","status_page_url":"https://status.qfield.cloud/","incident_message":null,"incident_timestamp_utc":null}
```

### Check SSL Certificate

```bash
# Check certificate details
openssl s_client -connect qfield.fibreflow.app:443 -servername qfield.fibreflow.app < /dev/null | openssl x509 -noout -dates
```

### Check DNS Resolution

```bash
# Verify DNS is pointing to correct IP
dig qfield.fibreflow.app

# Should return: 72.61.166.168
```

---

## Support

### Documentation
- **Custom Domain Setup:** [CUSTOM_DOMAIN.md](CUSTOM_DOMAIN.md)
- **Quick Start Guide:** [QUICKSTART_CUSTOM_DOMAIN.md](QUICKSTART_CUSTOM_DOMAIN.md)
- **Deployment Guide:** [DEPLOYMENT.md](DEPLOYMENT.md)
- **Troubleshooting:** [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **Access Information:** [ACCESS.md](ACCESS.md)

### Server Access

```bash
# SSH to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Check container status
cd /opt/qfieldcloud
docker compose ps

# View logs
docker compose logs -f app
docker compose logs -f nginx
```

### Contact

**Team:** Velocity Fibre
**Maintained by:** Louis du Plessis
**Deployed:** October 24, 2025
**Custom Domain:** October 31, 2025

---

## Recent Changes

### October 31, 2025
✅ Custom domain configured: `qfield.fibreflow.app`
✅ SSL certificate obtained for both domains
✅ DNS CNAME record added
✅ Nginx configuration updated
✅ Django ALLOWED_HOSTS updated
✅ Both URLs verified working

### October 24, 2025
✅ Initial QFieldCloud deployment
✅ SSL certificate for srv1083126.hstgr.cloud
✅ Automated backups to Backblaze B2
✅ User accounts created

---

**All systems operational! Ready for team use.** 🎉
