#!/bin/bash
# OES Sync Automation - Main Runner
# This script orchestrates the entire OES matching workflow

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "======================================================================"
echo "🚀 OES Sync Automation"
echo "======================================================================"
echo ""

# Step 1: Extract Home Connections from all projects
echo "Step 1/3: Extracting Home Connections from QFieldCloud..."
echo "----------------------------------------------------------------------"
python3 extract_home_connections_api.py
if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Home Connections extraction failed!"
    exit 1
fi

echo ""
echo ""

# Step 2: Match with OES Report
echo "Step 2/3: Matching with OES Report..."
echo "----------------------------------------------------------------------"
python3 match_oes_connections.py
if [ $? -ne 0 ]; then
    echo ""
    echo "❌ OES matching failed!"
    exit 1
fi

echo ""
echo ""

# Step 3: Import to QFieldCloud
echo "Step 3/3: Importing to QFieldCloud..."
echo "----------------------------------------------------------------------"
python3 import_to_qfield.py
if [ $? -ne 0 ]; then
    echo ""
    echo "❌ QFieldCloud import failed!"
    exit 1
fi

echo ""
echo "======================================================================"
echo "✅ OES Sync Complete!"
echo "======================================================================"
echo ""
echo "Output: ../data/matched_connections/matched_connections_latest.csv"
echo "QFieldCloud: https://qfield.fibreflow.app/projects/${QFIELD_OES_PROJECT_ID:-baf29cb3-2483-4924-b7c0-47953ac2851e}"
echo ""
