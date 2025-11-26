#!/usr/bin/env python3
"""
Extract Home Connections from all QFieldCloud projects
Combines all Home Connection layers into a single CSV with Drop Number, Latitude, Longitude
"""

import os
import sys
import psycopg2
import geopandas as gpd
import pandas as pd
from datetime import datetime
from pathlib import Path

# Database configuration
DB_CONFIG = {
    'host': '72.61.166.168',
    'port': 5433,
    'database': 'qfieldcloud_db',
    'user': 'qfieldcloud_db_admin',
    'password': 'c6ce1f02f798c5776fee9e6857f628ff775c75e5eb3b7753'
}

# Storage path on VPS (MinIO storage)
STORAGE_BASE_PATH = os.environ.get('QFIELD_STORAGE_PATH', '/var/lib/docker/volumes/qfieldcloud_minio_data1/_data/qfieldcloud-prod')

# Output configuration
OUTPUT_DIR = Path(__file__).parent.parent / 'data' / 'home_connections'
OUTPUT_FILE = OUTPUT_DIR / 'home_connections_all.csv'


def connect_db():
    """Connect to QFieldCloud database"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print(f"✅ Connected to database: {DB_CONFIG['database']}")
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        sys.exit(1)


def find_home_connection_layers(conn):
    """Find all Home Connection layers across all projects"""
    query = """
    WITH layers AS (
        SELECT
            p.id as project_id,
            p.name as project_name,
            jsonb_object_keys(p.project_details->'layers_by_id') as layer_id,
            p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'name' as layer_name,
            p.project_details->'layers_by_id'->jsonb_object_keys(p.project_details->'layers_by_id')->>'filename' as filename
        FROM core_project p
        WHERE p.project_details IS NOT NULL
    )
    SELECT * FROM layers
    WHERE layer_name ILIKE '%home%connection%'
       OR layer_name ILIKE '%home%'
    """

    try:
        df = pd.read_sql(query, conn)
        print(f"✅ Found {len(df)} Home Connection layers")
        return df
    except Exception as e:
        print(f"❌ Failed to query layers: {e}")
        return pd.DataFrame()


def get_file_storage_path(conn, project_id, filename):
    """Get the actual storage path for a GeoPackage file"""
    # Extract just the filename without path
    filename_only = os.path.basename(filename)

    query = """
    SELECT
        f.id,
        f.name,
        fv.content,
        fv.file_storage
    FROM filestorage_file f
    JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
    WHERE f.project_id = %s AND f.name = %s
    """

    try:
        cursor = conn.cursor()
        cursor.execute(query, (project_id, filename_only))
        result = cursor.fetchone()
        cursor.close()

        if result:
            file_id, name, content, storage = result
            # Construct full path
            full_path = os.path.join(STORAGE_BASE_PATH, content)
            return full_path
        return None
    except Exception as e:
        print(f"⚠️  Failed to get storage path: {e}")
        return None


def find_minio_file(base_path):
    """Find the actual file in MinIO's directory structure (looks for part.1)"""
    try:
        # MinIO stores files as: base_path/uuid/part.1
        if not os.path.exists(base_path):
            return None

        # Walk through subdirectories to find part.1
        for root, dirs, files in os.walk(base_path):
            if 'part.1' in files:
                return os.path.join(root, 'part.1')

        return None
    except Exception as e:
        print(f"⚠️  Error finding MinIO file: {e}")
        return None


def extract_coordinates_from_gpkg(gpkg_path, layer_name=None):
    """Extract Drop Number, Latitude, Longitude from GeoPackage"""
    try:
        # Handle MinIO storage format (check if it's a directory or not a file)
        if not os.path.isfile(gpkg_path):
            # Try to find part.1 file in MinIO structure
            minio_file = find_minio_file(gpkg_path)
            if minio_file:
                gpkg_path = minio_file
                print(f"   📦 Using MinIO file: {gpkg_path}")
            else:
                print(f"⚠️  File not found: {gpkg_path}")
                return pd.DataFrame()

        # Read GeoPackage
        gdf = gpd.read_file(gpkg_path, layer=layer_name if layer_name else 0)

        if gdf.empty:
            print(f"⚠️  Empty layer in {gpkg_path}")
            return pd.DataFrame()

        # Extract coordinates
        gdf['longitude'] = gdf.geometry.x
        gdf['latitude'] = gdf.geometry.y

        # Find Drop Number field (could be Label, Drop Number, drop_no, etc.)
        drop_field = None
        possible_fields = ['Label', 'label', 'Drop Number', 'drop_number', 'drop_no', 'DropNumber', 'DROP_NO']

        for field in possible_fields:
            if field in gdf.columns:
                drop_field = field
                break

        if not drop_field:
            print(f"⚠️  No Drop Number field found in {gpkg_path}. Available columns: {list(gdf.columns)}")
            # Use first non-geometry column as drop number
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

        print(f"✅ Extracted {len(result)} connections from {os.path.basename(gpkg_path)}")
        return result

    except Exception as e:
        print(f"❌ Failed to read {gpkg_path}: {e}")
        return pd.DataFrame()


def main():
    """Main extraction process"""
    print("=" * 70)
    print("🏠 Home Connections Extraction")
    print("=" * 70)

    # Connect to database
    conn = connect_db()

    # Find Home Connection layers
    layers_df = find_home_connection_layers(conn)

    if layers_df.empty:
        print("❌ No Home Connection layers found")
        conn.close()
        sys.exit(1)

    print("\n📋 Found layers:")
    for idx, row in layers_df.iterrows():
        print(f"   - {row['project_name']}: {row['layer_name']}")

    # Extract data from each layer
    all_connections = []

    for idx, row in layers_df.iterrows():
        print(f"\n🔍 Processing: {row['layer_name']} in {row['project_name']}")

        # Get file storage path
        gpkg_path = get_file_storage_path(conn, row['project_id'], row['filename'])

        if not gpkg_path:
            print(f"   ⚠️  Could not find storage path")
            continue

        print(f"   📂 Path: {gpkg_path}")

        # Extract coordinates
        connections = extract_coordinates_from_gpkg(gpkg_path)

        if not connections.empty:
            # Add source project info
            connections['source_project'] = row['project_name']
            connections['source_layer'] = row['layer_name']
            all_connections.append(connections)

    conn.close()

    # Combine all connections
    if not all_connections:
        print("\n❌ No connections extracted")
        sys.exit(1)

    combined_df = pd.concat(all_connections, ignore_index=True)

    # Remove duplicates based on Drop Number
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
