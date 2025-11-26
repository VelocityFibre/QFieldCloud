#!/usr/bin/env python3
"""
Poles Upload Script - Upload consolidated poles to QFieldCloud
Part of Poles Sync Module v1.0

Uploads consolidated pole layers to a QFieldCloud project:
- Creates three layers: Planted (green), Surveyed (blue), Unknown (gray)
- Auto-configures layer styling
- Handles file versioning
"""

import psycopg2
import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional
import uuid

# Database configuration
DB_CONFIG = {
    'host': 'ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech',
    'port': 5432,
    'database': 'neondb',
    'user': 'neondb_owner',
    'password': 'npg_ZmS1lhvnx9HW',
    'sslmode': 'require'
}

# Data directory
DATA_DIR = '/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/data'

# Layer configurations with styling
LAYER_CONFIGS = {
    'planted': {
        'file_name': 'Poles_Planted.geojson',
        'layer_name': 'Poles_Planted',
        'color': '#00C853',  # Green
        'description': 'Planted poles (PolePlant = Yes)',
        'symbol': 'circle',
        'size': 3.0
    },
    'surveyed': {
        'file_name': 'Poles_Surveyed.geojson',
        'layer_name': 'Poles_Surveyed',
        'color': '#2196F3',  # Blue
        'description': 'Surveyed poles not yet planted (PolePlant = No)',
        'symbol': 'circle',
        'size': 3.0
    },
    'unknown': {
        'file_name': 'Poles_Unknown.geojson',
        'layer_name': 'Poles_Unknown',
        'color': '#9E9E9E',  # Gray
        'description': 'Poles with unknown status (PolePlant = NULL)',
        'symbol': 'circle',
        'size': 3.0
    }
}


def connect_db() -> psycopg2.extensions.connection:
    """Connect to the Neon database"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print(f"✅ Connected to database: {DB_CONFIG['database']}")
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        raise


def get_project_info(conn, project_id: str) -> Optional[Dict[str, Any]]:
    """Get project information"""
    cursor = conn.cursor()

    try:
        query = """
            SELECT
                id,
                name,
                owner_id,
                created_at
            FROM core_project
            WHERE id = %s
        """
        cursor.execute(query, (project_id,))
        row = cursor.fetchone()

        if not row:
            return None

        return {
            'id': row[0],
            'name': row[1],
            'owner_id': row[2],
            'created_at': row[3].isoformat() if row[3] else None
        }

    except Exception as e:
        print(f"❌ Error getting project info: {e}")
        return None
    finally:
        cursor.close()


def create_or_update_file(conn, project_id: str, file_name: str,
                          content: str, file_type: str = 'layer') -> bool:
    """
    Create or update a file in QFieldCloud database

    This mimics how QFieldCloud stores files in the database
    """
    cursor = conn.cursor()

    try:
        # Check if file already exists
        cursor.execute("""
            SELECT id, latest_version_id
            FROM filestorage_file
            WHERE project_id = %s AND name = %s
        """, (project_id, file_name))

        existing = cursor.fetchone()

        if existing:
            file_id = existing[0]
            print(f"  📝 Updating existing file: {file_name}")

            # Create new version
            version_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT INTO filestorage_fileversion (
                    id, file_id, content, size, created_at
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                version_id,
                file_id,
                content.encode('utf-8') if isinstance(content, str) else content,
                len(content),
                datetime.utcnow()
            ))

            # Update file's latest version
            cursor.execute("""
                UPDATE filestorage_file
                SET latest_version_id = %s, updated_at = %s
                WHERE id = %s
            """, (version_id, datetime.utcnow(), file_id))

        else:
            # Create new file
            file_id = str(uuid.uuid4())
            version_id = str(uuid.uuid4())

            print(f"  ✨ Creating new file: {file_name}")

            # Create version first
            cursor.execute("""
                INSERT INTO filestorage_fileversion (
                    id, file_id, content, size, created_at
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                version_id,
                file_id,
                content.encode('utf-8') if isinstance(content, str) else content,
                len(content),
                datetime.utcnow()
            ))

            # Create file record
            cursor.execute("""
                INSERT INTO filestorage_file (
                    id, project_id, name, file_type, latest_version_id,
                    created_at, updated_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                file_id,
                project_id,
                file_name,
                file_type,
                version_id,
                datetime.utcnow(),
                datetime.utcnow()
            ))

        conn.commit()
        return True

    except Exception as e:
        print(f"  ❌ Error creating/updating file {file_name}: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()


def create_qgis_style(layer_config: Dict[str, Any]) -> str:
    """
    Create QGIS layer style XML

    This creates a simple point symbol with the specified color
    """
    color = layer_config['color'].lstrip('#')
    r = int(color[0:2], 16)
    g = int(color[2:4], 16)
    b = int(color[4:6], 16)
    size = layer_config['size']

    style_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<qgis version="3.22.0">
  <renderer-v2 type="singleSymbol">
    <symbols>
      <symbol type="marker" name="0">
        <layer class="SimpleMarker">
          <prop k="color" v="{r},{g},{b},255"/>
          <prop k="size" v="{size}"/>
          <prop k="size_unit" v="MM"/>
          <prop k="outline_style" v="solid"/>
          <prop k="outline_width" v="0.2"/>
          <prop k="outline_color" v="35,35,35,255"/>
        </layer>
      </symbol>
    </symbols>
  </renderer-v2>
</qgis>
"""
    return style_xml


def upload_layer(conn, project_id: str, status: str, layer_config: Dict[str, Any]) -> bool:
    """Upload a single layer with styling"""

    print(f"\n📤 Uploading {status} layer...")

    # Load GeoJSON data
    geojson_file = os.path.join(DATA_DIR, f'poles_{status}_latest.geojson')

    if not os.path.exists(geojson_file):
        print(f"  ⚠️ GeoJSON file not found: {geojson_file}")
        return False

    with open(geojson_file, 'r') as f:
        geojson_data = f.read()

    # Parse to check feature count
    geojson = json.loads(geojson_data)
    feature_count = len(geojson.get('features', []))

    if feature_count == 0:
        print(f"  ⚠️ No features in {status} layer, skipping")
        return True  # Not an error, just no data

    print(f"  📊 Features: {feature_count}")

    # Upload GeoJSON file
    file_name = layer_config['file_name']
    success = create_or_update_file(conn, project_id, file_name, geojson_data, 'layer')

    if not success:
        return False

    # Create and upload style file
    style_file_name = file_name.replace('.geojson', '.qml')
    style_xml = create_qgis_style(layer_config)
    success = create_or_update_file(conn, project_id, style_file_name, style_xml, 'style')

    if not success:
        return False

    print(f"  ✅ Uploaded {status} layer successfully")
    return True


def create_upload_summary(project_id: str, project_name: str,
                         results: Dict[str, bool]) -> Dict[str, Any]:
    """Create summary of upload operation"""

    # Load consolidation summary if available
    consolidation_summary = None
    summary_file = os.path.join(DATA_DIR, 'poles_combined_latest.json')

    if os.path.exists(summary_file):
        with open(summary_file, 'r') as f:
            combined = json.load(f)
            consolidation_summary = combined.get('metadata', {})

    summary = {
        'upload_date': datetime.utcnow().isoformat(),
        'destination_project_id': project_id,
        'destination_project_name': project_name,
        'layers_uploaded': {
            'planted': {
                'success': results.get('planted', False),
                'layer_name': LAYER_CONFIGS['planted']['layer_name'],
                'color': LAYER_CONFIGS['planted']['color']
            },
            'surveyed': {
                'success': results.get('surveyed', False),
                'layer_name': LAYER_CONFIGS['surveyed']['layer_name'],
                'color': LAYER_CONFIGS['surveyed']['color']
            },
            'unknown': {
                'success': results.get('unknown', False),
                'layer_name': LAYER_CONFIGS['unknown']['layer_name'],
                'color': LAYER_CONFIGS['unknown']['color']
            }
        },
        'consolidation_data': consolidation_summary
    }

    return summary


def main():
    """Main upload process"""

    if len(sys.argv) < 2:
        print("❌ Usage: python3 upload_poles.py <project_id>")
        print()
        print("Example:")
        print("  python3 upload_poles.py 4c2437c4-618e-435f-a125-41171bd5c4f7")
        return 1

    project_id = sys.argv[1]

    print("=" * 80)
    print("📤 Poles Upload Script v1.0")
    print("=" * 80)
    print()

    try:
        # Connect to database
        conn = connect_db()

        # Verify project exists
        project_info = get_project_info(conn, project_id)

        if not project_info:
            print(f"❌ Project not found: {project_id}")
            return 1

        print(f"📁 Target Project: {project_info['name']}")
        print(f"   Project ID: {project_id}")
        print()

        # Upload each layer
        results = {}

        for status in ['planted', 'surveyed', 'unknown']:
            layer_config = LAYER_CONFIGS[status]
            success = upload_layer(conn, project_id, status, layer_config)
            results[status] = success

        # Create summary
        summary = create_upload_summary(project_id, project_info['name'], results)

        # Save summary
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        summary_file = os.path.join(DATA_DIR, f'upload_summary_{timestamp}.json')
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)

        # Print results
        print()
        print("=" * 80)
        print("📊 UPLOAD SUMMARY")
        print("=" * 80)
        print(f"Destination Project: {project_info['name']}")
        print(f"Project ID: {project_id}")
        print()
        print("Layers Uploaded:")
        print(f"  🟢 Planted:   {'✅' if results.get('planted') else '❌'}")
        print(f"  🔵 Surveyed:  {'✅' if results.get('surveyed') else '❌'}")
        print(f"  ⚪ Unknown:   {'✅' if results.get('unknown') else '❌'}")
        print()

        # Overall success
        all_success = all(results.values())

        if all_success:
            print("=" * 80)
            print("✅ Upload Complete!")
            print("=" * 80)
            print()
            print("🎉 All pole layers have been uploaded to QFieldCloud")
            print()
            print("Next Steps:")
            print("  1. Open QFieldCloud project in QGIS")
            print("  2. Verify three pole layers appear:")
            print(f"     - {LAYER_CONFIGS['planted']['layer_name']} (green circles)")
            print(f"     - {LAYER_CONFIGS['surveyed']['layer_name']} (blue circles)")
            print(f"     - {LAYER_CONFIGS['unknown']['layer_name']} (gray circles)")
            print("  3. Sync project to mobile devices")
            print()
        else:
            print("=" * 80)
            print("⚠️ Upload Completed with Errors")
            print("=" * 80)
            print()
            print("Some layers failed to upload. Check errors above.")
            print()

        conn.close()

        return 0 if all_success else 1

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
