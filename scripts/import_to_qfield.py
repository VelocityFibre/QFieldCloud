#!/usr/bin/env python3
"""
Import matched OES connections to QFieldCloud project
Converts CSV to GeoPackage and uploads via API
"""

import os
import sys
import requests
import geopandas as gpd
import pandas as pd
from datetime import datetime
from pathlib import Path
from shapely.geometry import Point

# QFieldCloud API Configuration
API_BASE_URL = os.environ.get('QFIELD_API_URL', 'https://qfield.fibreflow.app/api/v1')
API_TOKEN = os.environ.get('QFIELD_API_TOKEN', 'GvkG0PflSnz8mhaB6Wh85kdPY2gL0552HAm02wfMp53zNXSOyf3V8CFweEZYs8PLpapraDRMaOJWb38GWuPr1xiGAfhxhRjx0HSm')

# Project configuration
DEFAULT_PROJECT_ID = os.environ.get('QFIELD_OES_PROJECT_ID', 'baf29cb3-2483-4924-b7c0-47953ac2851e')
LAYER_NAME = 'OES_Matched_Connections'

# File paths
SCRIPT_DIR = Path(__file__).parent
DATA_DIR = SCRIPT_DIR.parent / 'data'
INPUT_CSV = DATA_DIR / 'matched_connections' / 'matched_connections_latest.csv'
OUTPUT_GPKG = DATA_DIR / 'gpkg' / f'{LAYER_NAME}.gpkg'


def get_headers():
    """Get API headers with authentication"""
    return {
        'Authorization': f'Token {API_TOKEN}',
    }


def csv_to_geopackage(csv_path, gpkg_path, layer_name):
    """Convert CSV with Lat/Lon to GeoPackage with Point geometries"""
    print(f"📖 Reading CSV: {csv_path}")

    if not csv_path.exists():
        raise FileNotFoundError(f"Input CSV not found: {csv_path}")

    # Read CSV
    df = pd.read_csv(csv_path)
    print(f"   Rows: {len(df)}")
    print(f"   Columns: {list(df.columns)}")

    # Validate required columns
    required_cols = ['Drop Number', 'Latitude', 'Longitude']
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Remove rows with invalid coordinates
    df = df.dropna(subset=['Latitude', 'Longitude'])
    print(f"   Valid coordinates: {len(df)}")

    # Create Point geometries
    geometry = [Point(xy) for xy in zip(df['Longitude'], df['Latitude'])]

    # Create GeoDataFrame (WGS84 / EPSG:4326)
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')

    # Save to GeoPackage
    gpkg_path.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(gpkg_path, layer=layer_name, driver='GPKG')

    file_size_mb = gpkg_path.stat().st_size / (1024 * 1024)
    print(f"✅ Created GeoPackage: {gpkg_path}")
    print(f"   Size: {file_size_mb:.2f} MB")
    print(f"   Layer: {layer_name}")
    print(f"   Features: {len(gdf)}")

    return gpkg_path


def upload_to_qfield(project_id, gpkg_path):
    """Upload GeoPackage to QFieldCloud project"""
    print(f"\n📤 Uploading to QFieldCloud project: {project_id}")

    if not gpkg_path.exists():
        raise FileNotFoundError(f"GeoPackage not found: {gpkg_path}")

    filename = gpkg_path.name

    # Upload file
    url = f'{API_BASE_URL}/files/{project_id}/{filename}/'

    print(f"   URL: {url}")
    print(f"   File: {filename}")

    with open(gpkg_path, 'rb') as f:
        files = {'file': (filename, f, 'application/geopackage+sqlite3')}
        headers = get_headers()

        # Remove Content-Type from headers (requests will set it with boundary)
        headers.pop('Content-Type', None)

        response = requests.post(url, files=files, headers=headers)

        if response.status_code in [200, 201]:
            print(f"✅ Upload successful!")
            return True
        else:
            print(f"❌ Upload failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False


def get_project_info(project_id):
    """Get project information"""
    try:
        url = f'{API_BASE_URL}/projects/{project_id}/'
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        project = response.json()
        return project
    except Exception as e:
        print(f"⚠️  Failed to get project info: {e}")
        return None


def main(project_id=None):
    """Main import process"""
    print("=" * 70)
    print("📦 OES Import to QFieldCloud")
    print("=" * 70)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Use provided project ID or default
    project_id = project_id or DEFAULT_PROJECT_ID

    # Get project info
    project_info = get_project_info(project_id)
    if project_info:
        print(f"📋 Project: {project_info['name']}")
        print(f"   Owner: {project_info['owner']}")
        print(f"   ID: {project_id}")
    else:
        print(f"📋 Project ID: {project_id}")

    print(f"\n📁 Input CSV: {INPUT_CSV}")
    print(f"📁 Output GPKG: {OUTPUT_GPKG}")

    # Step 1: Convert CSV to GeoPackage
    print("\n" + "=" * 70)
    print("Step 1: Convert CSV to GeoPackage")
    print("=" * 70)

    try:
        gpkg_path = csv_to_geopackage(INPUT_CSV, OUTPUT_GPKG, LAYER_NAME)
    except Exception as e:
        print(f"❌ Conversion failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # Step 2: Upload to QFieldCloud
    print("\n" + "=" * 70)
    print("Step 2: Upload to QFieldCloud")
    print("=" * 70)

    try:
        success = upload_to_qfield(project_id, gpkg_path)

        if success:
            print("\n" + "=" * 70)
            print("✅ Import Complete!")
            print("=" * 70)
            print(f"Project: {project_info['name'] if project_info else project_id}")
            print(f"Layer: {LAYER_NAME}")
            print(f"View at: https://qfield.fibreflow.app/projects/{project_id}")
            return True
        else:
            print("\n❌ Import failed")
            sys.exit(1)

    except Exception as e:
        print(f"❌ Upload failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Import OES matched connections to QFieldCloud')
    parser.add_argument('--project-id', type=str, help='QFieldCloud project ID (optional)')

    args = parser.parse_args()

    try:
        main(project_id=args.project_id)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
