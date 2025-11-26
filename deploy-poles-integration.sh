#!/bin/bash
#
# Deploy Poles Sync Integration to VPS
# Integrates Poles Sync into existing OES Sync server at port 3000
#
# This will:
# 1. Backup existing OES sync server
# 2. Upload integrated server.js
# 3. Upload poles.html UI
# 4. Upload poles sync scripts
# 5. Create poles data directory
# 6. Restart PM2 service

set -e

VPS_USER="root"
VPS_HOST="72.61.166.168"
SSH_KEY="~/.ssh/qfield_vps"

echo "============================================"
echo "Poles Sync Integration Deployment"
echo "============================================"
echo ""
echo "VPS: $VPS_HOST"
echo "Target: http://72.61.166.168:3000/poles"
echo ""

# Check SSH connection
echo "→ Testing SSH connection..."
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "echo '✅ SSH connection successful'" || {
    echo "❌ SSH connection failed"
    exit 1
}

echo ""
echo "→ Creating backup of existing server..."
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "cp /root/qfield-sync-ui/server.js /root/qfield-sync-ui/server.js.backup-poles-$(date +%Y%m%d-%H%M%S)"

echo "→ Uploading integrated server.js..."
scp -i $SSH_KEY integrated-server.js $VPS_USER@$VPS_HOST:/root/qfield-sync-ui/server.js

echo "→ Uploading poles.html UI..."
scp -i $SSH_KEY public/poles.html $VPS_USER@$VPS_HOST:/root/qfield-sync-ui/public/

echo "→ Creating poles sync directories on VPS..."
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "mkdir -p /root/poles_sync/scripts /root/poles_sync/data"

echo "→ Uploading poles sync scripts..."
scp -i $SSH_KEY poles-sync-ui/scripts/extract_poles.py $VPS_USER@$VPS_HOST:/root/poles_sync/scripts/
scp -i $SSH_KEY poles-sync-ui/scripts/consolidate_poles.py $VPS_USER@$VPS_HOST:/root/poles_sync/scripts/
scp -i $SSH_KEY poles-sync-ui/scripts/upload_poles.py $VPS_USER@$VPS_HOST:/root/poles_sync/scripts/

echo "→ Creating poles sync wrapper script..."
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "cat > /root/poles_sync/scripts/sync-wrapper.sh" << 'EOF'
#!/bin/bash
#
# Poles Sync Wrapper Script
# Orchestrates the complete poles sync pipeline
#

SCRIPTS_DIR="/root/poles_sync/scripts"
DATA_DIR="/root/poles_sync/data"
PROJECT_ID="$1"

if [ -z "$PROJECT_ID" ]; then
    echo "❌ Error: Project ID required"
    echo "Usage: $0 <project-id>"
    exit 1
fi

echo "============================================"
echo "Poles Sync Pipeline"
echo "============================================"
echo "Project ID: $PROJECT_ID"
echo ""

# Step 1: Extract poles
echo "→ Step 1: Extracting poles from Home projects..."
cd "$SCRIPTS_DIR"
python3 extract_poles.py || {
    echo "❌ Extraction failed"
    exit 1
}
echo "✅ Extraction complete"
echo ""

# Step 2: Consolidate poles
echo "→ Step 2: Consolidating poles (removing duplicates)..."
python3 consolidate_poles.py || {
    echo "❌ Consolidation failed"
    exit 1
}
echo "✅ Consolidation complete"
echo ""

# Step 3: Upload to QFieldCloud
echo "→ Step 3: Uploading to QFieldCloud project..."
python3 upload_poles.py "$PROJECT_ID" || {
    echo "❌ Upload failed"
    exit 1
}
echo "✅ Upload complete"
echo ""

echo "============================================"
echo "✅ Poles Sync Complete!"
echo "============================================"
echo "Project: https://qfield.fibreflow.app/projects/$PROJECT_ID"
echo ""

exit 0
EOF

echo "→ Making wrapper script executable..."
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "chmod +x /root/poles_sync/scripts/sync-wrapper.sh"
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "chmod +x /root/poles_sync/scripts/*.py"

echo "→ Installing pg dependency for poles sync..."
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "cd /root/qfield-sync-ui && npm install pg --save" || echo "pg already installed"

echo "→ Restarting PM2 service..."
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "pm2 restart qfield-sync"

echo ""
echo "============================================"
echo "✅ Deployment Complete!"
echo "============================================"
echo ""
echo "Services available:"
echo "  OES Sync:   http://72.61.166.168:3000/"
echo "  Poles Sync: http://72.61.166.168:3000/poles"
echo ""
echo "Health check:"
echo "  curl http://72.61.166.168:3000/api/health"
echo ""
echo "PM2 status:"
ssh -i $SSH_KEY $VPS_USER@$VPS_HOST "pm2 list | grep qfield-sync"
echo ""
echo "Test in browser:"
echo "  - http://72.61.166.168:3000/poles"
echo ""
