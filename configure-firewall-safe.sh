#!/bin/bash
#
# SAFE UFW FIREWALL CONFIGURATION SCRIPT
# For: srv1083126.hstgr.cloud (72.61.166.168)
# Created: 2025-11-26
#
# ⚠️  CRITICAL: This script configures UFW firewall safely
# ⚠️  Run this script ONLY from an active SSH session
# ⚠️  Keep a second SSH session open as backup
# ⚠️  Have Hostinger web console available as emergency backup
#

set -e  # Exit on error

echo "============================================"
echo "SAFE UFW FIREWALL CONFIGURATION"
echo "============================================"
echo ""
echo "VPS: srv1083126.hstgr.cloud"
echo "IP:  72.61.166.168"
echo ""

# Verify running as root or with sudo
if [ "$EUID" -ne 0 ] && [ -z "$SUDO_USER" ]; then
    echo "❌ This script must be run as root or with sudo"
    exit 1
fi

echo "⚠️  WARNING: This script will configure UFW firewall"
echo "⚠️  Make sure you have:"
echo "    1. TWO SSH sessions open (keep one as backup)"
echo "    2. Access to Hostinger web console"
echo "    3. Reviewed the configuration below"
echo ""
echo "Ports that will be allowed:"
echo "  - 22/tcp   (SSH - CRITICAL)"
echo "  - 80/tcp   (HTTP - QFieldCloud)"
echo "  - 443/tcp  (HTTPS - QFieldCloud)"
echo "  - 5433/tcp (PostgreSQL - QFieldCloud)"
echo "  - 3000/tcp (OES Sync Module)"
echo "  - 3001/tcp (Poles Sync Module)"
echo ""
echo "Press ENTER to continue, or Ctrl+C to abort"
read -r

echo ""
echo "=== Step 1: Checking current UFW status ==="
ufw status verbose

echo ""
echo "=== Step 2: Disabling UFW (safe reset) ==="
ufw disable

echo ""
echo "=== Step 3: Resetting UFW to clean state ==="
ufw --force reset

echo ""
echo "=== Step 4: Setting default policies ==="
ufw default deny incoming
ufw default allow outgoing
echo "✅ Defaults set: deny incoming, allow outgoing"

echo ""
echo "=== Step 5: Allowing SSH (Port 22) - CRITICAL! ==="
ufw allow 22/tcp comment 'SSH - CRITICAL DO NOT REMOVE'
echo "✅ SSH rule added (port 22)"

echo ""
echo "=== Step 6: Allowing QFieldCloud services ==="
ufw allow 80/tcp comment 'QFieldCloud HTTP'
echo "✅ HTTP rule added (port 80)"

ufw allow 443/tcp comment 'QFieldCloud HTTPS'
echo "✅ HTTPS rule added (port 443)"

ufw allow 5433/tcp comment 'QFieldCloud PostgreSQL'
echo "✅ PostgreSQL rule added (port 5433)"

echo ""
echo "=== Step 7: Allowing Sync Module services ==="
ufw allow 3000/tcp comment 'OES Sync Module'
echo "✅ OES Sync rule added (port 3000)"

ufw allow 3001/tcp comment 'Poles Sync Module'
echo "✅ Poles Sync rule added (port 3001)"

echo ""
echo "=== Step 8: REVIEWING CONFIGURED RULES ==="
echo ""
ufw status numbered
echo ""

echo "⚠️  CHECKPOINT: Review the rules above"
echo "⚠️  CRITICAL: Verify port 22/tcp is in the list!"
echo ""
echo "Rules should include:"
echo "  [X] 22/tcp    ALLOW IN    Anywhere    # SSH - CRITICAL"
echo "  [X] 80/tcp    ALLOW IN    Anywhere    # QFieldCloud HTTP"
echo "  [X] 443/tcp   ALLOW IN    Anywhere    # QFieldCloud HTTPS"
echo "  [X] 5433/tcp  ALLOW IN    Anywhere    # QFieldCloud PostgreSQL"
echo "  [X] 3000/tcp  ALLOW IN    Anywhere    # OES Sync Module"
echo "  [X] 3001/tcp  ALLOW IN    Anywhere    # Poles Sync Module"
echo ""
echo "If port 22 is NOT listed above, press Ctrl+C NOW to abort!"
echo "Press ENTER to continue and enable the firewall"
read -r

echo ""
echo "=== Step 9: Enabling UFW firewall ==="
echo ""
echo "⚠️  Your connection may briefly pause - this is normal"
echo "⚠️  Do NOT close this terminal window"
echo ""

# Enable firewall
ufw --force enable

echo ""
echo "=== Step 10: Verifying final configuration ==="
echo ""
ufw status verbose

echo ""
echo "============================================"
echo "✅ FIREWALL CONFIGURATION COMPLETE!"
echo "============================================"
echo ""
echo "Next steps:"
echo "1. Keep this terminal open (backup session)"
echo "2. Open a NEW terminal on your local machine"
echo "3. Test SSH connection:"
echo "   ssh -i ~/.ssh/qfield_vps root@72.61.166.168"
echo ""
echo "4. If SSH works: ✅ Success! Safe to close this session"
echo "5. If SSH fails:  ⚠️  In THIS terminal, run:"
echo "   sudo ufw disable"
echo ""
echo "Test all services:"
echo "  curl -I https://qfield.fibreflow.app"
echo "  curl http://72.61.166.168:3000/health"
echo "  curl http://72.61.166.168:3001/health"
echo ""
echo "For recovery if locked out:"
echo "  - Use Hostinger web console"
echo "  - See: docs/deployment/EMERGENCY_RECOVERY.md"
echo ""
echo "Configuration saved: $(date)" >> /root/ufw-config-history.txt
echo ""
