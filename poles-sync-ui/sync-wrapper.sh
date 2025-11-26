#!/bin/bash
###############################################################################
# Poles Sync Wrapper Script
# Part of Poles Sync Module v1.0
#
# Executes the complete poles sync pipeline:
# 1. Extract poles from Home projects
# 2. Consolidate and merge duplicates
# 3. Upload to QFieldCloud project
###############################################################################

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS_DIR="$SCRIPT_DIR/scripts"
PROJECT_ID="$1"

# Check project ID provided
if [ -z "$PROJECT_ID" ]; then
    echo "❌ Error: Project ID required"
    echo "Usage: $0 <project_id>"
    exit 1
fi

echo "================================================================================"
echo "🚀 Poles Sync Pipeline"
echo "================================================================================"
echo "Target Project: $PROJECT_ID"
echo "Start Time: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

###############################################################################
# Step 1: Extract Poles
###############################################################################
echo "================================================================================"
echo "📥 STEP 1: Extracting Poles from Home Projects"
echo "================================================================================"
python3 "$SCRIPTS_DIR/extract_poles.py"

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Extraction failed!"
    exit 1
fi

echo ""

###############################################################################
# Step 2: Consolidate Poles
###############################################################################
echo "================================================================================"
echo "🔄 STEP 2: Consolidating and Merging Duplicates"
echo "================================================================================"
python3 "$SCRIPTS_DIR/consolidate_poles.py"

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Consolidation failed!"
    exit 1
fi

echo ""

###############################################################################
# Step 3: Upload to QFieldCloud
###############################################################################
echo "================================================================================"
echo "📤 STEP 3: Uploading to QFieldCloud"
echo "================================================================================"
python3 "$SCRIPTS_DIR/upload_poles.py" "$PROJECT_ID"

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Upload failed!"
    exit 1
fi

echo ""

###############################################################################
# Complete
###############################################################################
echo "================================================================================"
echo "✅ POLES SYNC COMPLETE!"
echo "================================================================================"
echo "End Time: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""
echo "🎉 All pole layers have been synced to project: $PROJECT_ID"
echo ""
echo "Next Steps:"
echo "  1. Open project in QFieldCloud/QGIS"
echo "  2. Verify three pole layers appear"
echo "  3. Sync to mobile devices"
echo ""

exit 0
