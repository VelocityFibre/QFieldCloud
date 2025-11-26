# VPS Firewall Configuration Guide - Safe Procedure

**⚠️ CRITICAL: Follow this guide exactly to avoid locking yourself out of the VPS**

**VPS:** srv1083126.hstgr.cloud (72.61.166.168)
**Firewall:** UFW (Uncomplicated Firewall)
**Created:** 2025-11-26

---

## 🚨 DANGER: Common Mistake That Locks You Out

**❌ NEVER DO THIS:**
```bash
sudo ufw enable  # Without rules configured first
# Result: INSTANT LOCKOUT - Cannot SSH back in!
```

**✅ ALWAYS DO THIS:**
```bash
sudo ufw allow 22/tcp   # Allow SSH FIRST
sudo ufw enable         # THEN enable firewall
```

---

## Table of Contents

1. [Pre-Flight Checklist](#pre-flight-checklist)
2. [Safe Configuration Procedure](#safe-configuration-procedure)
3. [Required Ports Reference](#required-ports-reference)
4. [Step-by-Step Configuration](#step-by-step-configuration)
5. [Verification Tests](#verification-tests)
6. [Emergency Recovery](#emergency-recovery)
7. [Common Mistakes](#common-mistakes)
8. [Advanced Configuration](#advanced-configuration)

---

## Pre-Flight Checklist

**Complete ALL items before touching the firewall:**

### 1. Backup Current State
- [ ] Have **TWO** SSH sessions open to the VPS
  ```bash
  # Terminal 1 (primary session)
  ssh -i ~/.ssh/qfield_vps root@72.61.166.168

  # Terminal 2 (backup session - keep this open!)
  ssh -i ~/.ssh/qfield_vps root@72.61.166.168
  ```

- [ ] Document current firewall status
  ```bash
  sudo ufw status verbose > ~/firewall-backup-$(date +%Y%m%d-%H%M%S).txt
  sudo iptables -L -n -v > ~/iptables-backup-$(date +%Y%m%d-%H%M%S).txt
  ```

- [ ] Verify current services are running
  ```bash
  # Note which ports are listening
  sudo netstat -tulpn | grep LISTEN > ~/listening-ports-$(date +%Y%m%d-%H%M%S).txt
  ```

### 2. Prepare Access to Web Console

- [ ] Open Hostinger control panel in browser: https://hpanel.hostinger.com
- [ ] Login and navigate to srv1083126.hstgr.cloud
- [ ] Locate the "Console" / "Web Terminal" option (but don't open yet)
- [ ] **Keep this browser tab open as emergency backup**

### 3. Check Current UFW State

```bash
# Is UFW installed?
which ufw
# Expected: /usr/sbin/ufw

# Current status
sudo ufw status
# If "Status: active" - STOP! See "Modifying Existing Rules" section
# If "Status: inactive" - Safe to proceed

# Check if any rules exist
sudo ufw status numbered
```

### 4. Verify You Have Root/Sudo Access

```bash
# Test sudo works
sudo whoami
# Expected output: root

# Verify you're logged in as root or can sudo
id
```

---

## Safe Configuration Procedure

### Phase 1: Disable Firewall (If Already Active)

**If UFW is already active, disable it first:**

```bash
# Check status
sudo ufw status

# If active, disable it
sudo ufw disable

# Confirm it's off
sudo ufw status
# Expected: Status: inactive
```

**⚠️ Keep both SSH sessions open during entire process**

---

### Phase 2: Configure Rules (While Firewall is OFF)

**Now configure all rules while firewall is safely disabled:**

#### Step 1: Reset to Clean State (Optional but Recommended)

```bash
# This removes all existing rules
sudo ufw --force reset

# Confirm reset
sudo ufw status
# Expected: Status: inactive
```

#### Step 2: Set Default Policies

```bash
# Deny all incoming (except what we explicitly allow)
sudo ufw default deny incoming

# Allow all outgoing
sudo ufw default allow outgoing

# Verify defaults
sudo ufw status verbose
```

#### Step 3: Allow SSH (MOST CRITICAL!)

```bash
# Allow SSH on port 22
sudo ufw allow 22/tcp

# Add comment for clarity
sudo ufw allow 22/tcp comment 'SSH - CRITICAL DO NOT REMOVE'

# Verify rule was added
sudo ufw status numbered
# Should show rule for port 22
```

**✅ CHECKPOINT: Verify SSH rule exists before proceeding**

#### Step 4: Allow QFieldCloud Services

```bash
# HTTP
sudo ufw allow 80/tcp comment 'QFieldCloud HTTP'

# HTTPS
sudo ufw allow 443/tcp comment 'QFieldCloud HTTPS'

# PostgreSQL (external access)
sudo ufw allow 5433/tcp comment 'QFieldCloud PostgreSQL'

# Verify all three rules added
sudo ufw status numbered
```

#### Step 5: Allow Sync Module Ports

```bash
# OES Sync web interface
sudo ufw allow 3000/tcp comment 'OES Sync Module'

# Poles Sync web interface
sudo ufw allow 3001/tcp comment 'Poles Sync Module'

# Verify rules added
sudo ufw status numbered
```

#### Step 6: (Optional) Allow Other Services

```bash
# MinIO console (if needed externally)
# sudo ufw allow 8010/tcp comment 'MinIO Console'

# SMTP4Dev (if needed externally)
# sudo ufw allow 8012/tcp comment 'SMTP4Dev'
```

---

### Phase 3: Review Configuration Before Enabling

**⚠️ CRITICAL CHECKPOINT: Review all rules**

```bash
# Show all configured rules
sudo ufw status numbered

# Expected output should include AT MINIMUM:
# [1] 22/tcp         ALLOW IN    Anywhere    # SSH - CRITICAL
# [2] 80/tcp         ALLOW IN    Anywhere    # HTTP
# [3] 443/tcp        ALLOW IN    Anywhere    # HTTPS
# [4] 5433/tcp       ALLOW IN    Anywhere    # PostgreSQL
# [5] 3000/tcp       ALLOW IN    Anywhere    # OES Sync
# [6] 3001/tcp       ALLOW IN    Anywhere    # Poles Sync
```

**✅ VERIFY: Port 22 is in the list above!**

**If port 22 is missing:**
```bash
# Add it now!
sudo ufw allow 22/tcp comment 'SSH - CRITICAL DO NOT REMOVE'
```

---

### Phase 4: Enable Firewall (The Moment of Truth)

**Final checks before enabling:**

- [ ] Port 22 rule exists (verified above)
- [ ] Two SSH sessions still open
- [ ] Hostinger web console tab still open
- [ ] All required services have rules

**Enable the firewall:**

```bash
# Enable UFW
sudo ufw enable

# You'll see: "Command may disrupt existing ssh connections. Proceed with operation (y|n)?"
# Type: y

# The connection might briefly pause - THIS IS NORMAL
# Wait 5-10 seconds
```

**✅ If you can still type commands, SSH is working!**

---

### Phase 5: Immediate Verification

**In your PRIMARY SSH session (Terminal 1):**

```bash
# Verify firewall is active
sudo ufw status verbose

# Expected output:
# Status: active
# Logging: on (low)
# Default: deny (incoming), allow (outgoing), disabled (routed)
# To                         Action      From
# --                         ------      ----
# 22/tcp                     ALLOW IN    Anywhere
# ...etc
```

**Keep this terminal open! Don't close it yet!**

---

### Phase 6: Test New Connection

**In Terminal 2 (or open a NEW terminal):**

```bash
# Test SSH from OUTSIDE the VPS
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# If successful: ✅ Firewall configured correctly!
# If fails: ⚠️ Use Terminal 1 to disable firewall: sudo ufw disable
```

**If SSH test succeeds:**
- ✅ Safe to close Terminal 1
- ✅ Firewall is properly configured
- ✅ Proceed to verification tests

**If SSH test fails:**
```bash
# In Terminal 1 (still open):
sudo ufw disable
sudo ufw allow 22/tcp
sudo ufw enable
# Try SSH test again
```

---

## Required Ports Reference

### Critical Ports (Must Always Be Open)

| Port | Service | Rule | Why Critical |
|------|---------|------|--------------|
| **22** | **SSH** | `sudo ufw allow 22/tcp` | **YOU WILL BE LOCKED OUT WITHOUT THIS** |

### QFieldCloud Ports

| Port | Service | Rule | Purpose |
|------|---------|------|---------|
| 80 | HTTP | `sudo ufw allow 80/tcp` | QFieldCloud web (redirects to HTTPS) |
| 443 | HTTPS | `sudo ufw allow 443/tcp` | QFieldCloud secure web access |
| 5433 | PostgreSQL | `sudo ufw allow 5433/tcp` | Remote database access |

### Sync Module Ports

| Port | Service | Rule | Purpose |
|------|---------|------|---------|
| 3000 | OES Sync | `sudo ufw allow 3000/tcp` | OES Sync web interface |
| 3001 | Poles Sync | `sudo ufw allow 3001/tcp` | Poles Sync web interface |

### Optional Ports (Internal Use - Generally Don't Need Firewall Rules)

| Port | Service | Why No Rule Needed |
|------|---------|-------------------|
| 5432 | PostgreSQL (internal) | Only accessible from Docker network |
| 8009-8010 | MinIO | Only accessible from Docker network |
| 8012 | SMTP4Dev | Only accessible from Docker network |
| 11211 | Memcached | Only accessible from Docker network |

---

## Step-by-Step Configuration

### Complete Command Sequence (Copy-Paste Safe)

**⚠️ Only run this after completing Pre-Flight Checklist**

```bash
# ============================================
# SAFE UFW CONFIGURATION SCRIPT
# ============================================

# 1. Check current status
echo "=== Current UFW Status ==="
sudo ufw status verbose

# 2. Disable if active (safe reset)
echo "=== Disabling UFW ==="
sudo ufw disable

# 3. Reset to clean state
echo "=== Resetting UFW ==="
sudo ufw --force reset

# 4. Set default policies
echo "=== Setting Default Policies ==="
sudo ufw default deny incoming
sudo ufw default allow outgoing

# 5. Allow SSH (CRITICAL!)
echo "=== Allowing SSH (Port 22) - CRITICAL ==="
sudo ufw allow 22/tcp comment 'SSH - CRITICAL DO NOT REMOVE'

# 6. Allow QFieldCloud services
echo "=== Allowing QFieldCloud Services ==="
sudo ufw allow 80/tcp comment 'QFieldCloud HTTP'
sudo ufw allow 443/tcp comment 'QFieldCloud HTTPS'
sudo ufw allow 5433/tcp comment 'QFieldCloud PostgreSQL'

# 7. Allow Sync modules
echo "=== Allowing Sync Modules ==="
sudo ufw allow 3000/tcp comment 'OES Sync Module'
sudo ufw allow 3001/tcp comment 'Poles Sync Module'

# 8. Review rules BEFORE enabling
echo "=== REVIEWING RULES (Verify port 22 is listed!) ==="
sudo ufw status numbered

echo ""
echo "⚠️  CHECKPOINT: Review the rules above"
echo "⚠️  Verify port 22/tcp is in the list"
echo "⚠️  Press ENTER to continue, or Ctrl+C to abort"
read

# 9. Enable firewall
echo "=== Enabling UFW ==="
sudo ufw --force enable

# 10. Verify active status
echo "=== Final Status ==="
sudo ufw status verbose

echo ""
echo "✅ Firewall configuration complete!"
echo "✅ Now test SSH from a NEW terminal:"
echo "   ssh -i ~/.ssh/qfield_vps root@72.61.166.168"
```

**Save this as:** `/root/configure-firewall-safe.sh`

**Make executable:**
```bash
chmod +x /root/configure-firewall-safe.sh
```

**Run it:**
```bash
/root/configure-firewall-safe.sh
```

---

## Verification Tests

### Test 1: Verify UFW Status

```bash
sudo ufw status verbose

# Expected output:
# Status: active
# Logging: on (low)
# Default: deny (incoming), allow (outgoing)
#
# To                         Action      From
# --                         ------      ----
# 22/tcp                     ALLOW IN    Anywhere
# 80/tcp                     ALLOW IN    Anywhere
# 443/tcp                    ALLOW IN    Anywhere
# 5433/tcp                   ALLOW IN    Anywhere
# 3000/tcp                   ALLOW IN    Anywhere
# 3001/tcp                   ALLOW IN    Anywhere
```

### Test 2: Test SSH (New Connection)

```bash
# From your local machine (NEW terminal)
ssh -i ~/.ssh/qfield_vps root@72.61.166.168

# Should connect without issues
# If timeout: FIREWALL PROBLEM - Use web console to disable
```

### Test 3: Test QFieldCloud Web Access

```bash
# From local machine
curl -I https://qfield.fibreflow.app

# Expected: HTTP/2 200 OK (or 301/302 redirect)

# Test API
curl https://qfield.fibreflow.app/api/v1/status/

# Expected: JSON response with status info
```

### Test 4: Test OES Sync

```bash
# From local machine or browser
curl http://72.61.166.168:3000/health

# Expected: {"success":true,"service":"qfield-sync",...}

# Or open in browser:
# http://72.61.166.168:3000
```

### Test 5: Test Poles Sync

```bash
# From local machine
curl http://72.61.166.168:3001/health

# Expected: {"success":true,"service":"poles-sync",...}
```

### Test 6: Test Database Access

```bash
# From local machine (not VPS)
psql -h 72.61.166.168 -p 5433 -U qfieldcloud_db_admin -d qfieldcloud_db -c "SELECT 1;"

# Expected: Single row with value 1
```

### Test 7: Verify All Services Accessible

```bash
# Complete test from local machine
ping -c 3 72.61.166.168              # Should respond
curl -I http://72.61.166.168         # Port 80 (should redirect)
curl -I https://qfield.fibreflow.app # Port 443 (should work)
curl http://72.61.166.168:3000/health # OES Sync
curl http://72.61.166.168:3001/health # Poles Sync
```

**✅ If all tests pass: Firewall is correctly configured!**

---

## Emergency Recovery

### Scenario 1: Locked Out (Cannot SSH)

**Symptoms:**
- SSH times out or connection refused
- Ping fails or times out
- Can't access any web services

**Recovery:**

1. **Use Hostinger Web Console:**
   - Login to https://hpanel.hostinger.com
   - Navigate to srv1083126.hstgr.cloud
   - Click "Console" or "Web Terminal"
   - Login as root

2. **Disable firewall:**
   ```bash
   sudo ufw disable
   ```

3. **Test SSH from outside:**
   ```bash
   ssh -i ~/.ssh/qfield_vps root@72.61.166.168
   ```

4. **If SSH works now:**
   - Firewall was the problem
   - Reconfigure properly (follow this guide)

5. **If SSH still doesn't work:**
   - Check if SSH service is running:
     ```bash
     systemctl status ssh
     ```
   - Restart SSH if needed:
     ```bash
     systemctl restart ssh
     ```

### Scenario 2: SSH Works But Services Don't

**Symptoms:**
- SSH works fine
- But web services (80, 443, 3000, 3001) don't respond

**Diagnosis:**
```bash
# Check which ports are allowed
sudo ufw status numbered

# Check which services are listening
sudo netstat -tulpn | grep LISTEN
```

**Fix:**
```bash
# Add missing port (example for port 3000)
sudo ufw allow 3000/tcp

# Reload firewall
sudo ufw reload

# Test again
curl http://localhost:3000/health
```

### Scenario 3: Firewall Won't Enable

**Symptoms:**
```bash
sudo ufw enable
# Error: Could not update running firewall
```

**Fix:**
```bash
# Check for conflicting firewall
sudo iptables -L

# If iptables has rules, flush them
sudo iptables -F
sudo iptables -X

# Try enabling UFW again
sudo ufw enable
```

### Scenario 4: Already Locked Out (No Web Console Access)

**If you can't access web console:**

1. **Contact Hostinger Support:**
   - Open ticket via Hostinger website/email
   - Subject: "Locked out of VPS srv1083126 due to firewall"
   - Message: "I enabled UFW without allowing SSH on srv1083126.hstgr.cloud (72.61.166.168). Please disable UFW via console."

2. **Provide these details:**
   - VPS: srv1083126.hstgr.cloud
   - IP: 72.61.166.168
   - Issue: UFW firewall blocking all access including SSH
   - Request: Disable UFW from backend

3. **Hostinger can:**
   - Access VPS via backend console
   - Run `ufw disable`
   - Restore your access

---

## Common Mistakes

### ❌ Mistake 1: Enabling Before Adding SSH Rule

```bash
# WRONG ORDER:
sudo ufw enable              # ← Enables with no rules
sudo ufw allow 22/tcp        # ← Too late, already locked out

# CORRECT ORDER:
sudo ufw allow 22/tcp        # ← Add rule FIRST
sudo ufw enable              # ← Then enable
```

### ❌ Mistake 2: Testing in Same SSH Session

```bash
# WRONG:
# Terminal 1: Enable firewall
# Terminal 1: Test if SSH works (still in same session)
# ✗ This doesn't test if NEW connections work!

# CORRECT:
# Terminal 1: Enable firewall (keep this open)
# Terminal 2: NEW SSH connection (tests if it works)
# ✓ This properly tests the firewall rules
```

### ❌ Mistake 3: Forgetting to Enable After Adding Rules

```bash
# Rules added but firewall not active:
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw status
# Shows: Status: inactive

# Solution:
sudo ufw enable
```

### ❌ Mistake 4: Allowing Wrong Port Number

```bash
# Wrong port:
sudo ufw allow 3000  # ← No protocol specified, might allow UDP too

# Correct:
sudo ufw allow 3000/tcp  # ← Specific to TCP
```

### ❌ Mistake 5: Not Keeping Backup SSH Session Open

```bash
# Dangerous:
# - Enable firewall
# - Close SSH session
# - Try to reconnect
# - Can't connect due to wrong rules
# - No backup session to fix it

# Safe:
# - Open 2 SSH sessions
# - Enable firewall in session 1
# - Keep session 1 open
# - Test new connection in session 2
# - If fails, use session 1 to fix
```

### ❌ Mistake 6: Blocking Outgoing Traffic

```bash
# WRONG:
sudo ufw default deny outgoing  # ← Breaks many services

# CORRECT:
sudo ufw default allow outgoing  # ← Required for most services
```

---

## Advanced Configuration

### Limit SSH to Specific IPs (More Secure)

**Only allow SSH from your office/home IP:**

```bash
# Delete existing rule for port 22
sudo ufw delete allow 22/tcp

# Allow SSH only from specific IP
sudo ufw allow from YOUR.IP.ADDRESS to any port 22 proto tcp comment 'SSH from office'

# Example:
sudo ufw allow from 102.168.1.100 to any port 22 proto tcp comment 'SSH from home'
```

**⚠️ WARNING:** If your IP changes, you'll be locked out! Only do this if you have:
- Static IP address
- Access to Hostinger web console as backup

### Rate Limiting SSH (Prevent Brute Force)

```bash
# Delete existing allow rule
sudo ufw delete allow 22/tcp

# Add rate-limited rule (max 6 connections per 30 seconds)
sudo ufw limit 22/tcp comment 'SSH rate limited'
```

### Allow Only Specific IPs for Sync Modules

**If you only access from known IPs:**

```bash
# Remove public access
sudo ufw delete allow 3000/tcp
sudo ufw delete allow 3001/tcp

# Allow only from specific IPs
sudo ufw allow from YOUR.IP.ADDRESS to any port 3000 proto tcp
sudo ufw allow from YOUR.IP.ADDRESS to any port 3001 proto tcp
```

### Logging Firewall Activity

```bash
# Enable logging
sudo ufw logging on

# View logs
sudo tail -f /var/log/ufw.log

# Log levels: off, low, medium, high, full
sudo ufw logging medium
```

### Allow Ping (ICMP)

```bash
# By default UFW blocks ping
# To allow ping:

# Edit UFW before.rules
sudo nano /etc/ufw/before.rules

# Find this section (usually near top):
# -A ufw-before-input -p icmp --icmp-type echo-request -j ACCEPT

# Make sure it's uncommented (no # at start)

# Reload UFW
sudo ufw reload

# Test
ping -c 3 72.61.166.168
```

---

## Firewall Management Commands

### View Status

```bash
# Basic status
sudo ufw status

# Detailed status
sudo ufw status verbose

# Numbered list (useful for deleting rules)
sudo ufw status numbered
```

### Add Rules

```bash
# Allow specific port
sudo ufw allow PORT/tcp

# Allow from specific IP
sudo ufw allow from IP_ADDRESS

# Allow from IP to specific port
sudo ufw allow from IP_ADDRESS to any port PORT proto tcp

# Allow port range
sudo ufw allow 8000:8010/tcp

# With comment
sudo ufw allow 3000/tcp comment 'OES Sync'
```

### Delete Rules

```bash
# Method 1: By rule number
sudo ufw status numbered  # Find rule number
sudo ufw delete NUMBER    # Delete by number

# Method 2: By rule specification
sudo ufw delete allow 3000/tcp

# Example:
sudo ufw status numbered
# [5] 3000/tcp     ALLOW IN    Anywhere
sudo ufw delete 5
```

### Modify Rules

```bash
# To modify: delete old rule, add new one
sudo ufw delete allow 3000/tcp
sudo ufw allow from 192.168.1.0/24 to any port 3000 proto tcp
```

### Reload/Restart

```bash
# Reload rules (apply changes without dropping connections)
sudo ufw reload

# Disable
sudo ufw disable

# Enable
sudo ufw enable

# Reset (remove all rules)
sudo ufw reset
```

---

## Maintenance Schedule

### Weekly Check

```bash
# Check firewall is still active
sudo ufw status

# Check for unauthorized changes
sudo ufw status numbered > /root/ufw-status-$(date +%Y%m%d).txt
diff /root/ufw-status-baseline.txt /root/ufw-status-$(date +%Y%m%d).txt
```

### Monthly Review

```bash
# Review firewall logs
sudo grep -i "UFW BLOCK" /var/log/ufw.log | tail -100

# Check for repeated blocked IPs (possible attacks)
sudo grep "UFW BLOCK" /var/log/ufw.log | awk '{print $12}' | sort | uniq -c | sort -nr | head -20
```

### After Changes

```bash
# Document changes
echo "$(date): Changed UFW rules - <description>" >> /root/ufw-changelog.txt

# Backup current rules
sudo ufw status numbered > /root/ufw-backup-$(date +%Y%m%d-%H%M%S).txt
```

---

## Quick Reference Card

### Emergency Commands

```bash
# Disable firewall (emergency)
sudo ufw disable

# Check status
sudo ufw status

# Show all rules
sudo ufw status numbered

# Delete rule by number
sudo ufw delete NUMBER
```

### Essential Rules for This VPS

```bash
sudo ufw allow 22/tcp      # SSH - CRITICAL
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS
sudo ufw allow 5433/tcp    # PostgreSQL
sudo ufw allow 3000/tcp    # OES Sync
sudo ufw allow 3001/tcp    # Poles Sync
```

### Safe Configuration Sequence

```bash
1. sudo ufw disable
2. sudo ufw reset
3. sudo ufw default deny incoming
4. sudo ufw default allow outgoing
5. sudo ufw allow 22/tcp
6. sudo ufw status numbered  # Verify SSH rule
7. sudo ufw enable
8. Test SSH from new terminal
```

---

## Checklist Summary

**Before touching firewall:**
- [ ] Open 2 SSH sessions
- [ ] Access Hostinger web console (keep tab open)
- [ ] Backup current rules
- [ ] Verify sudo access

**During configuration:**
- [ ] Disable UFW first
- [ ] Add SSH rule (22/tcp) FIRST
- [ ] Add all other required rules
- [ ] Review rules before enabling
- [ ] Keep backup SSH session open
- [ ] Enable UFW

**After enabling:**
- [ ] Test new SSH connection
- [ ] Test all services (HTTP, HTTPS, sync modules)
- [ ] Verify database access
- [ ] Document configuration
- [ ] Close backup SSH session only after tests pass

---

## Support Resources

**Documentation:**
- This guide: `docs/deployment/FIREWALL_CONFIGURATION_GUIDE.md`
- Recovery: `docs/deployment/VPS_RECOVERY_GUIDE.md` (to be created)

**Hostinger Support:**
- Control Panel: https://hpanel.hostinger.com
- Support: Open ticket in control panel
- Emergency: Use web console

**UFW Documentation:**
- Man page: `man ufw`
- Help: `sudo ufw --help`
- Ubuntu Guide: https://help.ubuntu.com/community/UFW

---

**Created:** 2025-11-26
**Last Updated:** 2025-11-26
**Version:** 1.0
**Author:** Claude Code (claude.ai/code)
**For:** Velocity Fibre QFieldCloud VPS (srv1083126.hstgr.cloud)

---

**⚠️ REMEMBER: Port 22 (SSH) must ALWAYS be allowed before enabling UFW!**
