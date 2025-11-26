# 🚨 VPS LOCKED OUT - Quick Fix Guide

**Status:** VPS is unreachable (firewall lockout)
**VPS:** srv1083126.hstgr.cloud (72.61.166.168)
**Solution:** 10-minute recovery via Hostinger web console

---

## What Happened

You enabled UFW firewall **without allowing SSH (port 22) first**.

**Result:** All incoming network traffic blocked, including SSH access.

---

## Quick Fix (3 Steps)

### 1. Open Hostinger Web Console (5 minutes)

1. Go to: **https://hpanel.hostinger.com**
2. Login
3. Find: **srv1083126.hstgr.cloud** (should show "Running")
4. Click: **"Manage"**
5. Look for: **"Console"** or **"Web Terminal"** button
6. Click it (black terminal window opens)

### 2. Disable Firewall (1 minute)

Type in the web console:

```bash
sudo ufw disable
```

Expected: `Firewall stopped and disabled on system startup`

### 3. Test SSH (2 minutes)

On your local machine:

```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

**✅ If SSH works: You're back in!**

---

## Configure Firewall Properly (After Recovery)

Once you have SSH access, run the safe configuration script:

```bash
# Upload script to VPS (from local machine)
scp -i ~/.ssh/qfield_vps configure-firewall-safe.sh root@72.61.166.168:/root/

# SSH to VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Run safe configuration script
chmod +x /root/configure-firewall-safe.sh
/root/configure-firewall-safe.sh

# Follow the prompts - it will configure firewall safely
```

**Or manually:**

```bash
sudo ufw reset
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH - ALWAYS FIRST!
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw allow 5433/tcp  # PostgreSQL
sudo ufw allow 3000/tcp  # OES Sync
sudo ufw allow 3001/tcp  # Poles Sync
sudo ufw enable
```

---

## Detailed Guides

**For step-by-step recovery:**
- See: `docs/deployment/EMERGENCY_RECOVERY.md`

**For safe firewall configuration:**
- See: `docs/deployment/FIREWALL_CONFIGURATION_GUIDE.md`

**Safe configuration script:**
- Location: `configure-firewall-safe.sh`

---

## Prevention

**Never do this:**
```bash
sudo ufw enable  # ❌ Without rules = lockout
```

**Always do this:**
```bash
sudo ufw allow 22/tcp  # ✅ Allow SSH first
sudo ufw enable        # ✅ Then enable
```

---

**Need help?** Contact Hostinger support via control panel

---

**Created:** 2025-11-26
**Quick Reference for:** VPS Firewall Lockout Recovery
