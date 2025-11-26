#!/bin/bash
#
# Marketing Sync - Main Wrapper Script
# Orchestrates the complete marketing activations sync process
#
# Usage: ./run_marketing_sync.sh PROJECT_ID YYYY-MM-DD
#

set -e  # Exit on error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="${MARKETING_DATA_DIR:-/root/marketing_sync/data}"

# Ensure data directory exists
mkdir -p "$DATA_DIR"

# Check arguments
if [ $# -lt 2 ]; then
    echo "Usage: $0 PROJECT_ID YYYY-MM-DD"
    exit 1
fi

PROJECT_ID="$1"
SYNC_DATE="$2"

# Validate date format
if ! date -d "$SYNC_DATE" >/dev/null 2>&1; then
    echo "❌ Invalid date format. Use YYYY-MM-DD"
    exit 1
fi

echo "=================================================================="
echo "Marketing Sync - Automated Process"
echo "=================================================================="
echo "Project ID: $PROJECT_ID"
echo "Sync Date:  $SYNC_DATE"
echo "Data Dir:   $DATA_DIR"
echo "=================================================================="
echo ""

# Step 1: Fetch marketing data from database
echo "Step 1/3: Fetching marketing data from FibreFlow database..."
echo "------------------------------------------------------------------"
python3 "$SCRIPT_DIR/fetch_marketing_data.py" "$SYNC_DATE"

if [ $? -ne 0 ]; then
    echo "❌ Failed to fetch marketing data"
    exit 1
fi

echo ""
echo "Step 2/3: Creating GeoPackage layer..."
echo "------------------------------------------------------------------"
python3 "$SCRIPT_DIR/create_marketing_layer.py" "$SYNC_DATE"

if [ $? -ne 0 ]; then
    echo "❌ Failed to create GeoPackage layer"
    exit 1
fi

echo ""
echo "Step 3/4: Uploading to QFieldCloud..."
echo "------------------------------------------------------------------"
python3 "$SCRIPT_DIR/upload_marketing_qfield.py" "$PROJECT_ID" "$SYNC_DATE"

if [ $? -ne 0 ]; then
    echo "❌ Failed to upload to QFieldCloud"
    exit 1
fi

echo ""
echo "Step 4/5: Configuring layer in QGIS project..."
echo "------------------------------------------------------------------"
python3 "$SCRIPT_DIR/configure_marketing_layer.py" "$PROJECT_ID" "$SYNC_DATE"

if [ $? -ne 0 ]; then
    echo "❌ Failed to configure layer"
    exit 1
fi

echo ""
echo "Step 5/5: Waiting for QFieldCloud processing..."
echo "------------------------------------------------------------------"
python3 "$SCRIPT_DIR/wait_for_processing.py" "$PROJECT_ID" "Marketing_${SYNC_DATE//-/_}"

echo ""
echo "=================================================================="
echo "✅ Marketing Sync Complete!"
echo "=================================================================="
echo "Project:    $PROJECT_ID"
echo "Date:       $SYNC_DATE"
echo "Layer name: Marketing_${SYNC_DATE//-/_}"
echo ""
echo "📱 Next steps:"
echo "   1. Open QField app on your device"
echo "   2. Sync/refresh the Fibertime_Projects project"
echo "   3. Look for 'Marketing' group with ${SYNC_DATE} layer"
echo "=================================================================="

exit 0
