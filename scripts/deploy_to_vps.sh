#!/bin/bash
# Deploy OES Sync Automation to VPS
# This script copies the automation scripts to the production VPS

set -e

VPS_HOST="root@72.61.166.168"
VPS_PATH="/root/oes_sync"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "======================================================================"
echo "📦 Deploying OES Sync Automation to VPS"
echo "======================================================================"
echo ""
echo "VPS: $VPS_HOST"
echo "Target path: $VPS_PATH"
echo ""

# Create directory on VPS
echo "Creating directory on VPS..."
ssh "$VPS_HOST" "mkdir -p $VPS_PATH/{scripts,data/{oes_reports,matched_connections,home_connections}}"

# Copy scripts
echo "Copying scripts..."
scp "$SCRIPT_DIR/extract_home_connections.py" "$VPS_HOST:$VPS_PATH/scripts/"
scp "$SCRIPT_DIR/match_oes_connections.py" "$VPS_HOST:$VPS_PATH/scripts/"
scp "$SCRIPT_DIR/run_oes_sync.sh" "$VPS_HOST:$VPS_PATH/scripts/"

# Make scripts executable
echo "Setting permissions..."
ssh "$VPS_HOST" "chmod +x $VPS_PATH/scripts/*.{sh,py}"

# Update storage path for VPS environment
echo "Configuring for VPS environment..."
ssh "$VPS_HOST" "sed -i \"s|/var/lib/docker/volumes/qfieldcloud_qfieldcloud-files/_data|/var/lib/docker/volumes/qfieldcloud_qfieldcloud-files/_data|g\" $VPS_PATH/scripts/extract_home_connections.py"

echo ""
echo "✅ Deployment complete!"
echo ""
echo "To run on VPS:"
echo "  ssh $VPS_HOST"
echo "  cd $VPS_PATH/scripts"
echo "  ./run_oes_sync.sh"
echo ""
