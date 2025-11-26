#!/usr/bin/env python3
"""
Marketing Sync - Create Layer
Converts marketing activations JSON to GeoPackage with Point geometries
"""

import os
import sys
import json
import geopandas as gpd
import pandas as pd
from datetime import datetime
from pathlib import Path
from shapely.geometry import Point

def json_to_geopackage(json_path, gpkg_path, layer_name):
    """
    Convert marketing JSON to GeoPackage with Point geometries

    Args:
        json_path: Path to input JSON file
        gpkg_path: Path to output GeoPackage
        layer_name: Name of the layer in the GeoPackage

    Returns:
        Path to created GeoPackage
    """
    print(f"📖 Reading JSON: {json_path}")

    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Input JSON not found: {json_path}")

    # Read JSON
    with open(json_path, 'r') as f:
        data = json.load(f)

    print(f"   Records: {len(data)}")

    if len(data) == 0:
        print("⚠️  No data to process")
        return None

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Validate required columns
    required_cols = ['drop_number', 'latitude', 'longitude']
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Remove rows with invalid coordinates
    df = df.dropna(subset=['latitude', 'longitude'])
    print(f"   Valid coordinates: {len(df)}")

    if len(df) == 0:
        print("⚠️  No valid coordinates found")
        return None

    # Create Point geometries (longitude, latitude order for Point)
    geometry = [Point(xy) for xy in zip(df['longitude'], df['latitude'])]

    # Create GeoDataFrame (WGS84 / EPSG:4326)
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')

    # Rename columns for better display in QField
    gdf = gdf.rename(columns={
        'drop_number': 'Drop_Number',
        'submitted_by': 'Submitted_By',
        'user_name': 'User_Name',
        'whatsapp_message_date': 'Submitted_At',
        'validation_message': 'Validation',
        'created_at': 'Created_At'
    })

    # Select only relevant columns for display
    display_columns = [
        'Drop_Number',
        'Submitted_By',
        'User_Name',
        'Submitted_At',
        'Validation',
        'geometry'
    ]

    # Keep only columns that exist
    display_columns = [col for col in display_columns if col in gdf.columns]
    gdf = gdf[display_columns]

    # Save to GeoPackage
    os.makedirs(os.path.dirname(gpkg_path), exist_ok=True)
    gdf.to_file(gpkg_path, layer=layer_name, driver='GPKG')

    file_size_mb = os.path.getsize(gpkg_path) / (1024 * 1024)
    print(f"✅ Created GeoPackage: {gpkg_path}")
    print(f"   Size: {file_size_mb:.2f} MB")
    print(f"   Layer: {layer_name}")
    print(f"   Features: {len(gdf)}")

    return gpkg_path

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 create_marketing_layer.py YYYY-MM-DD")
        sys.exit(1)

    sync_date = sys.argv[1]

    # Validate date format
    try:
        datetime.strptime(sync_date, '%Y-%m-%d')
    except ValueError:
        print("❌ Invalid date format. Use YYYY-MM-DD")
        sys.exit(1)

    print(f"=" * 60)
    print(f"Marketing Sync - Create Layer")
    print(f"Date: {sync_date}")
    print(f"=" * 60)

    # File paths
    data_dir = os.environ.get('MARKETING_DATA_DIR', '/root/marketing_sync/data')
    json_file = os.path.join(data_dir, f'marketing_{sync_date}.json')

    # Layer name with date (format: Marketing_2025_11_26)
    layer_name = f"Marketing_{sync_date.replace('-', '_')}"
    gpkg_file = os.path.join(data_dir, f'{layer_name}.gpkg')

    print(f"\n📁 Input JSON: {json_file}")
    print(f"📁 Output GPKG: {gpkg_file}")
    print(f"📁 Layer name: {layer_name}")

    # Create GeoPackage
    try:
        result = json_to_geopackage(json_file, gpkg_file, layer_name)

        if result:
            print(f"\n✅ Layer creation complete!")
            print(f"✅ Ready for upload to QFieldCloud")
        else:
            print(f"\n⚠️  No layer created (no data)")
            sys.exit(1)

    except Exception as e:
        print(f"❌ Layer creation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
