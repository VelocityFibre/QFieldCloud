#!/bin/bash
#
# Minimal Security Fix for OES Sync (Dev Environment)
# Only moves API token to .env file
#

set -e

APP_DIR="/root/qfield-sync-ui"

echo "🔧 Applying minimal security fix..."
echo ""

# Step 1: Create .env file
echo "1. Creating .env file..."
cat > "$APP_DIR/.env" <<'EOF'
# QFieldCloud API Token
QFIELD_API_TOKEN=YmFcDD4fNHu5P0j2i2xCn5AVt7JjmSnJOVHntObwCHHlE35nAE0C9LuNF9N0coTk5gNLcUsvYRUb0GH0ZJT2bGcyej5Y3apeVsPS

# Paths
OES_REPORTS_DIR=/root/oes_sync/data/oes_reports
SYNC_SCRIPT=/root/oes_sync/scripts/run_oes_sync.sh
EOF

chmod 600 "$APP_DIR/.env"
echo "   ✓ .env created"

# Step 2: Install dotenv package
echo "2. Installing dotenv..."
cd "$APP_DIR"
npm install --save dotenv --silent
echo "   ✓ dotenv installed"

# Step 3: Update server.js (minimal change)
echo "3. Updating server.js..."

# Backup original
cp server.js server.js.backup-$(date +%Y%m%d-%H%M%S)

# Add dotenv at top
sed -i "1s;^;require('dotenv').config();\n\n;" server.js

# Replace hardcoded token with env var
sed -i "s/const QFIELD_API_TOKEN = '[^']*';/const QFIELD_API_TOKEN = process.env.QFIELD_API_TOKEN;/" server.js

echo "   ✓ server.js updated"

# Step 4: Restart
echo "4. Restarting PM2..."
pm2 restart qfield-sync
echo "   ✓ Restarted"

echo ""
echo "✅ Done! API token is now in .env file (not in source code)"
echo ""
echo "⚠️  Important: Add .env to .gitignore if using git"
