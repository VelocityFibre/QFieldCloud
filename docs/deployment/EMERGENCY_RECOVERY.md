# Emergency VPS Recovery - Quick Guide

**VPS:** srv1083126.hstgr.cloud (72.61.166.168)
**Status:** LOCKED OUT
**Last Updated:** 2025-11-26

---

## 🚨 You're Locked Out - Fast Recovery

### Symptoms
- SSH times out
- Ping fails (100% packet loss)
- Web services unreachable (ERR_CONNECTION_RESET)
- VPS shows "Running" in Hostinger panel

### Cause
Firewall (UFW) enabled without allowing SSH (port 22)

---

## Recovery Steps (10 Minutes)

### Step 1: Access Hostinger Control Panel (2 min)

1. **Open browser:**
   - Go to: https://hpanel.hostinger.com
   - Login with your Hostinger credentials

2. **Find your VPS:**
   - Look for: **srv1083126.hstgr.cloud**
   - IP: **72.61.166.168**
   - Should show: **"Running"**

3. **Click "Manage"**

### Step 2: Open Web Console (3 min)

**Look for one of these buttons/links:**
- "Console"
- "Web Terminal"
- "VNC Console"
- "Browser SSH"
- "Launch Console"

**Usually located:**
- Left sidebar under "Access" or "Management"
- Top menu bar
- Or in a dropdown menu

**Click it** - A black terminal window should open

### Step 3: Disable Firewall (1 min)

**In the web console terminal, type:**

```bash
# Login as root (if prompted for password, use VPS root password)
# Then run:

sudo ufw disable
```

**Expected output:**
```
Firewall stopped and disabled on system startup
```

**Verify it's off:**
```bash
sudo ufw status
```

**Expected output:**
```
Status: inactive
```

### Step 4: Test SSH Access (2 min)

**Open terminal on your local machine:**

```bash
# Test ping
ping -c 3 72.61.166.168

# If ping works, try SSH:
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

**✅ If SSH connects: You're back in! Continue to Step 5**

**❌ If SSH still fails:**
```bash
# In web console, check SSH service:
systemctl status ssh

# If not running:
systemctl start ssh
systemctl enable ssh

# Try SSH again from local machine
```

### Step 5: Configure Firewall Properly (5 min)

**Now that you have SSH access, configure firewall correctly:**

**From your SSH session (not web console):**

```bash
# 1. Reset UFW
sudo ufw --force reset

# 2. Set defaults
sudo ufw default deny incoming
sudo ufw default allow outgoing

# 3. Allow SSH FIRST (CRITICAL!)
sudo ufw allow 22/tcp

# 4. Allow QFieldCloud
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 5433/tcp

# 5. Allow sync modules
sudo ufw allow 3000/tcp
sudo ufw allow 3001/tcp

# 6. Review rules (verify port 22 is listed!)
sudo ufw status numbered

# 7. Enable (ONLY if port 22 is in the list above)
sudo ufw enable

# 8. Test in NEW terminal (keep this one open!)
```

**In a NEW terminal on your machine:**
```bash
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
```

**If new SSH works: ✅ Done!**

---

## Alternative: Contact Hostinger Support

**If you can't find web console:**

1. **In Hostinger control panel, look for:**
   - "Support" button
   - Chat icon
   - Help/Support link

2. **Send this message:**
   ```
   Subject: Locked out of VPS srv1083126 - Need UFW disabled

   Hello,

   I enabled UFW firewall on VPS srv1083126.hstgr.cloud (72.61.166.168)
   without allowing SSH first, and am now completely locked out.

   Can you please disable UFW via backend console so I can regain SSH access?

   Command needed: sudo ufw disable

   Thank you!
   ```

3. **Wait for response** (usually within 1-2 hours)

---

## Verification Checklist

After recovery, verify all services work:

```bash
# From local machine:

# 1. SSH
ssh -i ~/.ssh/qfield_vps root@72.61.166.168
# Should connect ✅

# 2. QFieldCloud HTTPS
curl -I https://qfield.fibreflow.app
# Should return HTTP headers ✅

# 3. OES Sync
curl http://72.61.166.168:3000/health
# Should return JSON ✅

# 4. Poles Sync
curl http://72.61.166.168:3001/health
# Should return JSON ✅

# 5. Database
psql -h 72.61.166.168 -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT 1;"
# Should connect ✅
```

---

## Prevent This From Happening Again

**Never enable firewall without SSH rule:**

```bash
# ❌ WRONG - Will lock you out:
sudo ufw enable

# ✅ CORRECT - Always allow SSH first:
sudo ufw allow 22/tcp
sudo ufw enable
```

**Follow the detailed guide:**
- See: `docs/deployment/FIREWALL_CONFIGURATION_GUIDE.md`

**Keep web console handy:**
- Bookmark: https://hpanel.hostinger.com
- Know where to find the console button

---

## Quick Command Reference

### In Web Console

```bash
# Disable firewall (emergency)
sudo ufw disable

# Check status
sudo ufw status

# Start SSH service
systemctl start ssh

# Check SSH is running
systemctl status ssh
```

### After Regaining SSH Access

```bash
# Proper firewall setup
sudo ufw reset
sudo ufw allow 22/tcp    # SSH - CRITICAL!
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw allow 5433/tcp  # PostgreSQL
sudo ufw allow 3000/tcp  # OES Sync
sudo ufw allow 3001/tcp  # Poles Sync
sudo ufw enable

# Verify
sudo ufw status numbered
```

---

## Hostinger Web Console Locations

**Common locations in control panel:**

**Sidebar:**
- VPS Management → Console
- Access → Web Terminal
- Tools → Console

**Top Menu:**
- Management → Console
- Quick Actions → Console

**VPS Dashboard:**
- Look for terminal/console icon
- "Launch Console" button
- "Browser SSH" link

**Still can't find it?**
- Search box: Type "console" or "terminal"
- Or click every menu option until you find it
- Or contact support (they can point you to it)

---

## What Went Wrong

**Timeline:**
1. Firewall was disabled (all ports open)
2. Someone ran: `sudo ufw enable`
3. UFW enabled with default rules (deny all incoming)
4. No SSH rule existed (port 22 blocked)
5. **Result:** Instant lockout from all network access

**Why VPS still shows "Running":**
- VPS is actually running fine
- Services inside are working
- But firewall blocks all incoming network traffic
- So you can't reach it from outside

**Why ping fails:**
- UFW blocks ICMP (ping) by default
- Even though VPS is up and running

---

## Timeline to Recovery

| Step | Time | What You Do |
|------|------|-------------|
| 1 | 2 min | Login to Hostinger, find VPS |
| 2 | 3 min | Locate and open web console |
| 3 | 1 min | Run `sudo ufw disable` |
| 4 | 2 min | Test SSH from local machine |
| 5 | 5 min | Configure firewall properly |
| **Total** | **~15 min** | Back online with secure firewall |

---

## Post-Recovery Actions

**Once you're back in:**

1. **Document what happened:**
   ```bash
   echo "$(date): Locked out due to UFW enabled without SSH rule. Recovered via web console." >> /root/incident-log.txt
   ```

2. **Review firewall guide:**
   - Read: `docs/deployment/FIREWALL_CONFIGURATION_GUIDE.md`
   - Understand the proper procedure

3. **Set up monitoring:**
   - Use UptimeRobot: https://uptimerobot.com
   - Monitor: https://qfield.fibreflow.app
   - Get alerts if VPS becomes unreachable

4. **Bookmark web console:**
   - Save Hostinger control panel link
   - Document how to access web console

5. **Test recovery procedure:**
   - Practice using web console
   - Know where to find it before emergency

---

**Remember:** Always allow port 22 BEFORE enabling firewall!

---

**Created:** 2025-11-26
**For:** srv1083126.hstgr.cloud VPS Recovery
**By:** Claude Code
