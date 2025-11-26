#!/usr/bin/env python3
"""
Marketing Sync - Upload to QFieldCloud
Uploads marketing activations GeoPackage to QFieldCloud project
"""

import os
import sys
import requests
import urllib3
from datetime import datetime
from pathlib import Path

# Disable SSL warnings (self-signed cert on QFieldCloud)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# QFieldCloud API Configuration
API_BASE_URL = os.environ.get('QFIELD_API_URL', 'https://qfield.fibreflow.app/api/v1')
API_TOKEN = os.environ.get('QFIELD_API_TOKEN', 'GvkG0PflSnz8mhaB6Wh85kdPY2gL0552HAm02wfMp53zNXSOyf3V8CFweEZYs8PLpapraDRMaOJWb38GWuPr1xiGAfhxhRjx0HSm')

def get_headers():
    """Get API headers with authentication"""
    return {
        'Authorization': f'Token {API_TOKEN}',
    }

def get_project_info(project_id):
    """Get project information"""
    try:
        url = f'{API_BASE_URL}/projects/{project_id}/'
        response = requests.get(url, headers=get_headers(), verify=False)
        response.raise_for_status()
        project = response.json()
        return project
    except Exception as e:
        print(f"⚠️  Failed to get project info: {e}")
        return None

def upload_to_qfield(project_id, gpkg_path):
    """
    Upload GeoPackage to QFieldCloud project

    Args:
        project_id: QFieldCloud project UUID
        gpkg_path: Path to GeoPackage file

    Returns:
        Boolean indicating success
    """
    print(f"\n📤 Uploading to QFieldCloud project: {project_id}")

    if not os.path.exists(gpkg_path):
        raise FileNotFoundError(f"GeoPackage not found: {gpkg_path}")

    filename = os.path.basename(gpkg_path)

    # Upload file
    url = f'{API_BASE_URL}/files/{project_id}/{filename}/'

    print(f"   URL: {url}")
    print(f"   File: {filename}")

    with open(gpkg_path, 'rb') as f:
        files = {'file': (filename, f, 'application/geopackage+sqlite3')}
        headers = get_headers()

        # Remove Content-Type from headers (requests will set it with boundary)
        headers.pop('Content-Type', None)

        response = requests.post(url, files=files, headers=headers, verify=False)

        if response.status_code in [200, 201]:
            print(f"✅ Upload successful!")
            print(f"✅ Synced: {filename}")
            return True
        else:
            print(f"❌ Upload failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 upload_marketing_qfield.py PROJECT_ID YYYY-MM-DD")
        sys.exit(1)

    project_id = sys.argv[1]
    sync_date = sys.argv[2]

    # Validate date format
    try:
        datetime.strptime(sync_date, '%Y-%m-%d')
    except ValueError:
        print("❌ Invalid date format. Use YYYY-MM-DD")
        sys.exit(1)

    print(f"=" * 60)
    print(f"Marketing Sync - Upload to QFieldCloud")
    print(f"Date: {sync_date}")
    print(f"=" * 60)

    # Get project info
    project_info = get_project_info(project_id)
    if project_info:
        print(f"📋 Project: {project_info['name']}")
        print(f"   Owner: {project_info['owner']}")
        print(f"   ID: {project_id}")
    else:
        print(f"📋 Project ID: {project_id}")

    # File paths
    data_dir = os.environ.get('MARKETING_DATA_DIR', '/root/marketing_sync/data')
    layer_name = f"Marketing_{sync_date.replace('-', '_')}"
    gpkg_file = os.path.join(data_dir, f'{layer_name}.gpkg')

    print(f"\n📁 GeoPackage: {gpkg_file}")
    print(f"📁 Layer name: {layer_name}")

    # Upload to QFieldCloud
    try:
        success = upload_to_qfield(project_id, gpkg_file)

        if success:
            print(f"\n✅ Upload complete!")
            print(f"✅ Project: {project_info['name'] if project_info else project_id}")
            print(f"✅ Layer: {layer_name}")
            print(f"✅ View at: https://qfield.fibreflow.app/projects/{project_id}")
            return True
        else:
            print(f"\n❌ Upload failed")
            sys.exit(1)

    except Exception as e:
        print(f"❌ Upload failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
