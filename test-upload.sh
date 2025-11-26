#!/bin/bash

# QFieldCloud Upload Test Script
# Tests file upload functionality after deployment

VPS_HOST="srv1083126.hstgr.cloud"
TEST_PROJECT="upload-test-$(date +%s)"

echo "================================================"
echo "QFieldCloud Upload Test"
echo "================================================"
echo ""
echo "Target: https://$VPS_HOST"
echo "Test Project: $TEST_PROJECT"
echo ""

# Check if jq is installed
if ! command -v jq &> /dev/null; then
    echo "Error: jq is required but not installed"
    echo "Install with: sudo apt-get install jq"
    exit 1
fi

# Check if curl is installed
if ! command -v curl &> /dev/null; then
    echo "Error: curl is required but not installed"
    exit 1
fi

echo -n "Enter your QFieldCloud username: "
read USERNAME

echo -n "Enter your QFieldCloud password: "
read -s PASSWORD
echo ""

echo ""
echo "[Step 1/5] Logging in..."
LOGIN_RESPONSE=$(curl -s -X POST "https://$VPS_HOST/api/v1/auth/login/" \
    -H "Content-Type: application/json" \
    -d "{\"username\":\"$USERNAME\",\"password\":\"$PASSWORD\"}")

TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.token')

if [ "$TOKEN" == "null" ] || [ -z "$TOKEN" ]; then
    echo "✗ Login failed!"
    echo "Response: $LOGIN_RESPONSE"
    exit 1
fi

echo "✓ Logged in successfully"

echo ""
echo "[Step 2/5] Creating test project..."
PROJECT_RESPONSE=$(curl -s -X POST "https://$VPS_HOST/api/v1/projects/" \
    -H "Authorization: Token $TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"name\":\"$TEST_PROJECT\",\"description\":\"Upload functionality test\"}")

PROJECT_ID=$(echo $PROJECT_RESPONSE | jq -r '.id')

if [ "$PROJECT_ID" == "null" ] || [ -z "$PROJECT_ID" ]; then
    echo "✗ Project creation failed!"
    echo "Response: $PROJECT_RESPONSE"
    exit 1
fi

echo "✓ Created project: $PROJECT_ID"

echo ""
echo "[Step 3/5] Creating test file..."
TEST_FILE="/tmp/qfield-test-$(date +%s).txt"
echo "This is a test file for QFieldCloud upload functionality." > $TEST_FILE
echo "Generated at: $(date)" >> $TEST_FILE
echo "Project: $TEST_PROJECT" >> $TEST_FILE

echo ""
echo "[Step 4/5] Uploading test file..."
UPLOAD_RESPONSE=$(curl -s -X POST "https://$VPS_HOST/api/v1/files/$PROJECT_ID/upload/" \
    -H "Authorization: Token $TOKEN" \
    -F "file=@$TEST_FILE")

UPLOAD_STATUS=$(echo $UPLOAD_RESPONSE | jq -r '.status // "unknown"')

echo "Upload response: $UPLOAD_RESPONSE"

if [ "$UPLOAD_STATUS" == "success" ] || echo $UPLOAD_RESPONSE | grep -q "successfully"; then
    echo "✓ File uploaded successfully"
else
    echo "⚠ Upload completed, checking status..."
fi

echo ""
echo "[Step 5/5] Verifying upload in storage..."

# Wait a moment for processing
sleep 3

# Check project status
PROJECT_STATUS=$(curl -s -X GET "https://$VPS_HOST/api/v1/projects/$PROJECT_ID/" \
    -H "Authorization: Token $TOKEN")

echo ""
echo "Project Status:"
echo $PROJECT_STATUS | jq '.'

# List files in project
FILES_RESPONSE=$(curl -s -X GET "https://$VPS_HOST/api/v1/files/$PROJECT_ID/" \
    -H "Authorization: Token $TOKEN")

echo ""
echo "Files in Project:"
echo $FILES_RESPONSE | jq '.'

# Cleanup
rm -f $TEST_FILE

echo ""
echo "================================================"
echo "Test Complete"
echo "================================================"
echo ""
echo "Key Indicators:"
echo "- Project should have 'active' or 'ok' status (NOT 'failed')"
echo "- File should appear in the files list"
echo "- MinIO storage should contain the file"
echo ""
echo "To verify in MinIO Console:"
echo "1. Open: http://$VPS_HOST:8010"
echo "2. Login with credentials from .env (MINIO_ROOT_USER/PASSWORD)"
echo "3. Navigate to 'qfieldcloud-prod' bucket"
echo "4. Look for uploaded files"
echo ""
