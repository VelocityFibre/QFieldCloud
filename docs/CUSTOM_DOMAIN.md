# Custom Domain Setup: qfield.fibreflow.app

**Status:** 📝 Ready to Deploy
**Domain:** qfield.fibreflow.app
**Previous URL:** srv1083126.hstgr.cloud

---

## Overview

This guide walks you through setting up QFieldCloud to use the custom domain `qfield.fibreflow.app` instead of the default Hostinger URL.

**Why a subdomain?**
- Main domain (`fibreflow.app`) is already used by Vercel for Next.js app
- Subdomain (`qfield.fibreflow.app`) allows independent management
- No conflicts with existing web application
- Cleaner URLs for users

---

## Prerequisites

- [x] QFieldCloud running on Hostinger VPS (72.61.166.168)
- [x] Access to xneelo Control Panel (for DNS)
- [x] SSH access to VPS
- [ ] DNS configured (see Step 1 below)

---

## Step 1: Configure DNS in xneelo

### Access DNS Settings

1. Log in to [xneelo Control Panel](https://my.xneelo.co.za)
2. Click on **fibreflow.app** in your websites list
3. Navigate to **DNS Settings** or **Manage DNS**

### Add CNAME Record

Add the following DNS record:

| Type  | Name/Host | Value/Points To              | TTL  |
|-------|-----------|------------------------------|------|
| CNAME | qfield    | srv1083126.hstgr.cloud       | 3600 |

**Or use A record if CNAME is not available:**

| Type | Name/Host | Value/Points To | TTL  |
|------|-----------|-----------------|------|
| A    | qfield    | 72.61.166.168   | 3600 |

### Verify DNS Propagation

Wait 5-60 minutes for DNS propagation, then verify:

```bash
# Check DNS resolution
dig qfield.fibreflow.app
nslookup qfield.fibreflow.app

# Should point to 72.61.166.168
```

---

## Step 2: Upload Setup Script to VPS

From your local machine:

```bash
# Copy setup script to VPS
scp -i ~/.ssh/qfield_vps config/setup-qfield-domain.sh root@72.61.166.168:/root/

# Or if you don't have the SSH key locally, copy the content manually
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

---

## Step 3: Run Setup Script on VPS

```bash
# Connect to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Make script executable
chmod +x /root/setup-qfield-domain.sh

# Run setup script
bash /root/setup-qfield-domain.sh
```

### What the Script Does

The automated script will:

1. ✅ Install nginx (reverse proxy)
2. ✅ Install certbot (for SSL certificates)
3. ✅ Create nginx configuration for qfield.fibreflow.app
4. ✅ Enable the site
5. ✅ Test nginx configuration
6. ✅ Obtain SSL certificate from Let's Encrypt
7. ✅ Update QFieldCloud environment variables
8. ✅ Restart QFieldCloud services

**Note:** The script will pause before obtaining the SSL certificate to ensure DNS is configured. Press Enter to continue when DNS is ready.

---

## Step 4: Verify Setup

### Test the New URL

```bash
# Test HTTP redirect
curl -I http://qfield.fibreflow.app

# Test HTTPS
curl -I https://qfield.fibreflow.app

# Test API
curl https://qfield.fibreflow.app/api/v1/status/
```

### Check Services

```bash
# Check nginx status
systemctl status nginx

# Check QFieldCloud logs
cd /opt/qfieldcloud
docker compose logs -f app
```

### Access Admin Panel

Open in browser:
- **Main URL:** https://qfield.fibreflow.app
- **Admin:** https://qfield.fibreflow.app/admin/

---

## Step 5: Update User Devices

### QField Mobile App

1. Open QField app
2. Go to **Settings** → **Cloud** → **Servers**
3. Edit existing server or add new:
   - **Server URL:** `https://qfield.fibreflow.app`
   - **Username:** (your username)
   - **Password:** (your password)

### QGIS QFieldSync Plugin

1. Open QGIS
2. Go to **QFieldSync** → **Settings** → **Connections**
3. Edit existing connection:
   - **URL:** `https://qfield.fibreflow.app`
   - **Username:** (your username)
   - **Password:** (your password)

---

## Manual Setup (Alternative)

If you prefer to set up manually instead of using the script:

### 1. Install nginx

```bash
apt update
apt install -y nginx
```

### 2. Create nginx Configuration

```bash
nano /etc/nginx/sites-available/qfield.fibreflow.app
```

Paste the configuration from `config/nginx-qfield-fibreflow.conf`

### 3. Enable Site

```bash
ln -s /etc/nginx/sites-available/qfield.fibreflow.app /etc/nginx/sites-enabled/
rm /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx
```

### 4. Install Certbot and Get SSL

```bash
apt install -y certbot python3-certbot-nginx
certbot --nginx -d qfield.fibreflow.app
```

### 5. Update QFieldCloud Config

```bash
cd /opt/qfieldcloud
nano .env
```

Add or update:
```env
QFIELDCLOUD_HOST=qfield.fibreflow.app
QFIELDCLOUD_PROTOCOL=https
```

### 6. Restart Services

```bash
docker compose restart
```

---

## Troubleshooting

### DNS Not Resolving

**Problem:** `qfield.fibreflow.app` doesn't resolve to VPS IP

**Solution:**
```bash
# Check DNS
dig qfield.fibreflow.app

# Wait longer for propagation (can take up to 48 hours, usually 5-60 minutes)
```

### SSL Certificate Error

**Problem:** Certbot fails to obtain certificate

**Solution:**
```bash
# Ensure DNS is pointing to VPS first
# Check nginx is running
systemctl status nginx

# Check port 80 is accessible
curl http://qfield.fibreflow.app

# Try manual certificate
certbot certonly --nginx -d qfield.fibreflow.app
```

### 502 Bad Gateway

**Problem:** Nginx shows 502 error

**Solution:**
```bash
# Check QFieldCloud is running
docker compose ps

# Check app is listening on port 8011
netstat -tlnp | grep 8011

# Restart services
docker compose restart
```

### Old URL Still Shows

**Problem:** Application still references srv1083126.hstgr.cloud

**Solution:**
```bash
# Verify environment variables
cd /opt/qfieldcloud
grep QFIELDCLOUD_HOST .env

# Should show: QFIELDCLOUD_HOST=qfield.fibreflow.app

# Restart to apply changes
docker compose restart
```

---

## Configuration Files

### Nginx Configuration
**Location on VPS:** `/etc/nginx/sites-available/qfield.fibreflow.app`
**Local backup:** `config/nginx-qfield-fibreflow.conf`

### Setup Script
**Location:** `config/setup-qfield-domain.sh`
**Purpose:** Automated deployment of custom domain

### QFieldCloud Environment
**Location on VPS:** `/opt/qfieldcloud/.env`
**Backup created:** `/opt/qfieldcloud/.env.backup.YYYYMMDD_HHMMSS`

---

## Important Notes

✅ **Both URLs Work:** The old URL (srv1083126.hstgr.cloud) will continue to work alongside the new domain

✅ **SSL Auto-Renewal:** Let's Encrypt certificates auto-renew via certbot systemd timer

✅ **No Downtime:** Setup can be done without stopping existing services

⚠️ **Backup Created:** Original .env is backed up before modifications

⚠️ **DNS Propagation:** Allow time for DNS changes to propagate globally

---

## Next Steps

After setup is complete:

1. ✅ Test new URL in browser
2. ✅ Update mobile devices
3. ✅ Update QGIS connections
4. ✅ Notify team members of new URL
5. ✅ Update documentation/wiki with new URL
6. ✅ Consider deprecating old URL in future

---

## Rollback

If you need to revert to the old URL:

```bash
# SSH to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Restore backup
cd /opt/qfieldcloud
cp .env.backup.YYYYMMDD_HHMMSS .env

# Restart
docker compose restart

# Optional: Disable nginx
systemctl stop nginx
systemctl disable nginx
```

---

## Support

- **QFieldCloud Logs:** `docker compose logs -f app`
- **Nginx Logs:** `tail -f /var/log/nginx/error.log`
- **SSL Logs:** `tail -f /var/log/letsencrypt/letsencrypt.log`
- **QField Docs:** https://docs.qfield.org

---

**Deployed by:** Velocity Fibre Team
**Date:** November 2024
**Assisted by:** Claude (Anthropic AI)
