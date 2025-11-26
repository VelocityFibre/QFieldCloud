# Quick Start: Custom Domain Setup

**Goal:** Set up `https://qfield.fibreflow.app` for QFieldCloud

---

## 📋 Checklist

- [ ] Configure DNS in xneelo
- [ ] Wait for DNS propagation (5-60 mins)
- [ ] Run automated setup script on VPS
- [ ] Test new URL
- [ ] Update user devices

---

## Step 1: DNS Configuration (xneelo)

1. Login to [xneelo Control Panel](https://my.xneelo.co.za)
2. Click **fibreflow.app** → **DNS Settings**
3. Add CNAME record:
   ```
   Type:  CNAME
   Host:  qfield
   Value: srv1083126.hstgr.cloud
   TTL:   3600
   ```
4. Save and wait 5-60 minutes

### Verify DNS
```bash
dig qfield.fibreflow.app
# Should show: 72.61.166.168
```

---

## Step 2: Upload Setup Script

```bash
# From your local machine
scp -i ~/.ssh/qfield_vps \
    config/setup-qfield-domain.sh \
    root@72.61.166.168:/root/
```

---

## Step 3: Run Setup on VPS

```bash
# Connect to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Run setup
chmod +x /root/setup-qfield-domain.sh
bash /root/setup-qfield-domain.sh
```

The script will:
- Install nginx
- Install certbot
- Create nginx config
- Obtain SSL certificate
- Update QFieldCloud config
- Restart services

---

## Step 4: Test

```bash
# Test HTTPS
curl -I https://qfield.fibreflow.app

# Test API
curl https://qfield.fibreflow.app/api/v1/status/
```

**Open in browser:**
- Main: https://qfield.fibreflow.app
- Admin: https://qfield.fibreflow.app/admin/

---

## Step 5: Update Devices

### Mobile App
Settings → Cloud → Edit Server
```
Server: https://qfield.fibreflow.app
```

### QGIS Plugin
QFieldSync → Settings → Edit Connection
```
URL: https://qfield.fibreflow.app
```

---

## 🆘 Quick Troubleshooting

**DNS not resolving?**
```bash
dig qfield.fibreflow.app
# Wait longer or check xneelo DNS settings
```

**SSL certificate failed?**
```bash
# Ensure DNS points to VPS first
certbot certonly --nginx -d qfield.fibreflow.app
```

**502 Bad Gateway?**
```bash
# Check QFieldCloud is running
docker compose ps
docker compose restart
```

---

## 📚 Full Documentation

See [CUSTOM_DOMAIN.md](CUSTOM_DOMAIN.md) for detailed setup, manual installation, and troubleshooting.

---

**Time Required:** ~15-30 minutes (including DNS propagation)
**Difficulty:** Easy (automated script)
