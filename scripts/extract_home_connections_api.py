#!/usr/bin/env python3
"""
Extract Home Connections from all QFieldCloud projects using API
Combines all Home Connection layers into a single CSV with Drop Number, Latitude, Longitude
"""

import os
import sys
import requests
import geopandas as gpd
import pandas as pd
from datetime import datetime
from pathlib import Path
import tempfile

# QFieldCloud API Configuration
API_BASE_URL = os.environ.get('QFIELD_API_URL', 'https://qfield.fibreflow.app/api/v1')
API_TOKEN = os.environ.get('QFIELD_API_TOKEN', 'GvkG0PflSnz8mhaB6Wh85kdPY2gL0552HAm02wfMp53zNXSOyf3V8CFweEZYs8PLpapraDRMaOJWb38GWuPr1xiGAfhxhRjx0HSm')

# Output configuration
OUTPUT_DIR = Path(__file__).parent.parent / 'data' / 'home_connections'
OUTPUT_FILE = OUTPUT_DIR / 'home_connections_all.csv'


def get_headers():
    """Get API headers with authentication"""
    return {
        'Authorization': f'Token {API_TOKEN}',
        'Content-Type': 'application/json'
    }


def list_projects():
    """List all projects via API"""
    try:
        url = f'{API_BASE_URL}/projects/'
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        projects = response.json()
        print(f"✅ Found {len(projects)} projects")
        return projects
    except Exception as e:
        print(f"❌ Failed to list projects: {e}")
        return []


def list_project_files(project_id):
    """List files for a specific project"""
    try:
        url = f'{API_BASE_URL}/files/{project_id}/'
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        files = response.json()
        return files
    except Exception as e:
        print(f"⚠️  Failed to list files for project {project_id}: {e}")
        return []


def download_file(project_id, filename, output_path):
    """Download a file from QFieldCloud"""
    try:
        url = f'{API_BASE_URL}/files/{project_id}/{filename}'
        response = requests.get(url, headers=get_headers(), stream=True)
        response.raise_for_status()

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return True
    except Exception as e:
        print(f"⚠️  Failed to download {filename}: {e}")
        return False


def extract_coordinates_from_gpkg(gpkg_path):
    """Extract Drop Number, Latitude, Longitude from GeoPackage"""
    try:
        if not os.path.exists(gpkg_path):
            print(f"⚠️  File not found: {gpkg_path}")
            return pd.DataFrame()

        # Read GeoPackage
        gdf = gpd.read_file(gpkg_path)

        if gdf.empty:
            print(f"⚠️  Empty layer in {gpkg_path}")
            return pd.DataFrame()

        # Extract coordinates
        gdf['longitude'] = gdf.geometry.x
        gdf['latitude'] = gdf.geometry.y

        # Find Drop Number field (prioritize label_1 for Home Connection layers)
        drop_field = None
        possible_fields = ['label_1', 'Pole Nr', 'pole_nr', 'Drop Number', 'drop_number', 'drop_no', 'DropNumber', 'DROP_NO', 'Label', 'label']

        for field in possible_fields:
            if field in gdf.columns:
                drop_field = field
                break

        if not drop_field:
            print(f"⚠️  No Drop Number field found. Available columns: {list(gdf.columns)}")
            non_geom_cols = [col for col in gdf.columns if col not in ['geometry', 'latitude', 'longitude']]
            if non_geom_cols:
                drop_field = non_geom_cols[0]
                print(f"   Using '{drop_field}' as Drop Number field")

        # Create output dataframe
        result = pd.DataFrame({
            'Drop Number': gdf[drop_field] if drop_field else gdf.index,
            'Latitude': gdf['latitude'],
            'Longitude': gdf['longitude']
        })

        print(f"✅ Extracted {len(result)} connections")
        return result

    except Exception as e:
        print(f"❌ Failed to read {gpkg_path}: {e}")
        return pd.DataFrame()


def main():
    """Main extraction process using API"""
    print("=" * 70)
    print("🏠 Home Connections Extraction (via API)")
    print("=" * 70)
    print(f"API: {API_BASE_URL}")

    # List all projects
    projects = list_projects()

    if not projects:
        print("❌ No projects found")
        sys.exit(1)

    # Find projects with Home Connection layers
    all_connections = []
    temp_dir = tempfile.mkdtemp()

    for project in projects:
        project_id = project['id']
        project_name = project['name']

        print(f"\n🔍 Checking project: {project_name}")

        # List files
        files = list_project_files(project_id)

        # Find Home Connection GeoPackage files
        home_files = [f for f in files if 'home' in f['name'].lower() and f['name'].endswith('.gpkg')]

        if not home_files:
            print(f"   ⏭️  No Home Connection files found")
            continue

        for file_info in home_files:
            filename = file_info['name']
            print(f"   📥 Downloading: {filename}")

            # Download file to temp directory
            temp_file = os.path.join(temp_dir, filename)
            if download_file(project_id, filename, temp_file):
                # Extract coordinates
                connections = extract_coordinates_from_gpkg(temp_file)

                if not connections.empty:
                    connections['source_project'] = project_name
                    connections['source_file'] = filename
                    all_connections.append(connections)

                # Clean up temp file
                os.remove(temp_file)

    # Clean up temp directory
    os.rmdir(temp_dir)

    # Combine all connections
    if not all_connections:
        print("\n❌ No connections extracted")
        sys.exit(1)

    combined_df = pd.concat(all_connections, ignore_index=True)

    # Remove duplicates
    original_count = len(combined_df)
    combined_df = combined_df.drop_duplicates(subset=['Drop Number'], keep='first')
    duplicate_count = original_count - len(combined_df)

    print("\n" + "=" * 70)
    print(f"📊 Summary:")
    print(f"   Total connections extracted: {original_count}")
    print(f"   Duplicates removed: {duplicate_count}")
    print(f"   Unique connections: {len(combined_df)}")
    print("=" * 70)

    # Save to CSV
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    combined_df.to_csv(OUTPUT_FILE, index=False, columns=['Drop Number', 'Latitude', 'Longitude'])

    print(f"\n✅ Saved to: {OUTPUT_FILE}")
    print(f"   Columns: Drop Number, Latitude, Longitude")

    # Show sample
    print("\n📋 Sample data:")
    print(combined_df[['Drop Number', 'Latitude', 'Longitude']].head(10).to_string(index=False))

    return OUTPUT_FILE


if __name__ == '__main__':
    try:
        output_file = main()
        print(f"\n✅ Extraction complete!")
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Extraction failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
