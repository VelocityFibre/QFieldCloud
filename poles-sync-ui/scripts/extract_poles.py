#!/usr/bin/env python3
"""
Poles Extraction Script - Extract all poles from Home projects
Part of Poles Sync Module v1.0

Extracts all pole data from QFieldCloud "Home" projects in the database.
Supports various PolePlant field variations and categorizes poles by status.
"""

import psycopg2
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

# Database configuration
DB_CONFIG = {
    'host': 'ep-late-cake-a8xp8sl0-pooler.eastus2.azure.neon.tech',
    'port': 5432,
    'database': 'neondb',
    'user': 'neondb_owner',
    'password': 'npg_ZmS1lhvnx9HW',
    'sslmode': 'require'
}

# Possible field name variations for "PolePlant"
POLE_PLANT_VARIATIONS = [
    'PolePlant',
    'Pole Planted',
    'pole_planted',
    'pole_plant',
    'PolePlanted',
    'poleplant',
    'Planted',
    'planted'
]

# Output directory
OUTPUT_DIR = '/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/data'


def connect_db() -> psycopg2.extensions.connection:
    """Connect to the Neon database"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print(f"✅ Connected to database: {DB_CONFIG['database']}")
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        raise


def find_home_projects(conn) -> List[Dict[str, Any]]:
    """Find all 'Home' projects in the database"""
    cursor = conn.cursor()

    query = """
        SELECT
            id,
            name,
            the_qgis_file_name,
            created_at
        FROM core_project
        WHERE name ILIKE '%Home%'
        ORDER BY name
    """

    try:
        cursor.execute(query)
        projects = []

        for row in cursor.fetchall():
            projects.append({
                'id': row[0],
                'name': row[1],
                'qgis_file': row[2],
                'created_at': row[3].isoformat() if row[3] else None
            })

        print(f"✅ Found {len(projects)} Home projects")
        return projects

    except Exception as e:
        print(f"❌ Error finding Home projects: {e}")
        raise
    finally:
        cursor.close()


def get_pole_layer_name(conn, project_id: str) -> Optional[str]:
    """Find the pole layer name for a project"""
    cursor = conn.cursor()

    # Try common pole layer name patterns
    patterns = [
        '%pole%',
        '%Pole%',
        '%POLE%'
    ]

    try:
        for pattern in patterns:
            query = """
                SELECT DISTINCT f.name
                FROM filestorage_file f
                WHERE f.project_id = %s
                AND f.name ILIKE %s
                AND f.file_type = 'layer'
                LIMIT 1
            """
            cursor.execute(query, (project_id, pattern))
            result = cursor.fetchone()
            if result:
                return result[0]

        return None

    except Exception as e:
        print(f"⚠️ Error finding pole layer for project {project_id}: {e}")
        return None
    finally:
        cursor.close()


def extract_poles_from_project(conn, project: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract all poles from a single project"""
    cursor = conn.cursor()
    project_id = project['id']
    project_name = project['name']

    # Find the pole layer
    pole_layer = get_pole_layer_name(conn, project_id)

    if not pole_layer:
        print(f"⚠️ No pole layer found for project: {project_name}")
        return []

    print(f"📍 Extracting poles from: {project_name} (layer: {pole_layer})")

    try:
        # Get the file and its latest version
        query = """
            SELECT fv.content
            FROM filestorage_file f
            JOIN filestorage_fileversion fv ON f.latest_version_id = fv.id
            WHERE f.project_id = %s
            AND f.name = %s
            LIMIT 1
        """
        cursor.execute(query, (project_id, pole_layer))
        result = cursor.fetchone()

        if not result or not result[0]:
            print(f"⚠️ No data found for pole layer in {project_name}")
            return []

        # Parse GeoJSON content
        try:
            geojson = json.loads(result[0])
        except json.JSONDecodeError:
            # Try decoding as bytes
            geojson = json.loads(result[0].decode('utf-8') if isinstance(result[0], bytes) else result[0])

        features = geojson.get('features', [])

        if not features:
            print(f"⚠️ No features found in pole layer for {project_name}")
            return []

        # Extract poles with metadata
        poles = []
        for feature in features:
            properties = feature.get('properties', {})
            geometry = feature.get('geometry', {})

            # Find PolePlant field (handle variations)
            pole_plant_value = None
            pole_plant_field = None

            for field_name in POLE_PLANT_VARIATIONS:
                if field_name in properties:
                    pole_plant_value = properties[field_name]
                    pole_plant_field = field_name
                    break

            # Categorize status
            status = categorize_pole_status(pole_plant_value)

            pole = {
                'project_id': project_id,
                'project_name': project_name,
                'pole_layer': pole_layer,
                'geometry': geometry,
                'coordinates': geometry.get('coordinates', []),
                'pole_plant_field': pole_plant_field,
                'pole_plant_value': pole_plant_value,
                'status': status,
                'properties': properties,
                'extracted_at': datetime.utcnow().isoformat()
            }

            poles.append(pole)

        print(f"✅ Extracted {len(poles)} poles from {project_name}")
        return poles

    except Exception as e:
        print(f"❌ Error extracting poles from {project_name}: {e}")
        return []
    finally:
        cursor.close()


def categorize_pole_status(pole_plant_value: Any) -> str:
    """
    Categorize pole status based on PolePlant value

    Returns:
        'planted' - PolePlant = 'Yes'
        'surveyed' - PolePlant = 'No'
        'unknown' - PolePlant is NULL or other value
    """
    if pole_plant_value is None:
        return 'unknown'

    # Convert to string and normalize
    value_str = str(pole_plant_value).strip().lower()

    if value_str in ['yes', 'y', '1', 'true', 'planted']:
        return 'planted'
    elif value_str in ['no', 'n', '0', 'false', 'not planted', 'surveyed']:
        return 'surveyed'
    else:
        return 'unknown'


def save_extraction_results(poles: List[Dict[str, Any]], summary: Dict[str, Any]):
    """Save extraction results to files"""

    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')

    # Save raw poles data
    poles_file = os.path.join(OUTPUT_DIR, f'poles_raw_{timestamp}.json')
    with open(poles_file, 'w') as f:
        json.dump(poles, f, indent=2)
    print(f"✅ Saved raw poles data: {poles_file}")

    # Save latest (for consolidation script)
    latest_file = os.path.join(OUTPUT_DIR, 'poles_raw_latest.json')
    with open(latest_file, 'w') as f:
        json.dump(poles, f, indent=2)
    print(f"✅ Saved latest poles data: {latest_file}")

    # Save summary
    summary_file = os.path.join(OUTPUT_DIR, f'extraction_summary_{timestamp}.json')
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"✅ Saved extraction summary: {summary_file}")

    return poles_file, summary_file


def main():
    """Main extraction process"""
    print("=" * 80)
    print("🚀 Poles Extraction Script v1.0")
    print("=" * 80)
    print()

    try:
        # Connect to database
        conn = connect_db()

        # Find all Home projects
        projects = find_home_projects(conn)

        if not projects:
            print("❌ No Home projects found!")
            return

        print(f"\n📊 Processing {len(projects)} Home projects...")
        print()

        # Extract poles from all projects
        all_poles = []
        projects_with_poles = 0

        for i, project in enumerate(projects, 1):
            print(f"[{i}/{len(projects)}] Processing: {project['name']}")
            poles = extract_poles_from_project(conn, project)

            if poles:
                all_poles.extend(poles)
                projects_with_poles += 1

            print()

        # Categorize results
        planted = [p for p in all_poles if p['status'] == 'planted']
        surveyed = [p for p in all_poles if p['status'] == 'surveyed']
        unknown = [p for p in all_poles if p['status'] == 'unknown']

        # Create summary
        summary = {
            'extraction_date': datetime.utcnow().isoformat(),
            'total_projects_scanned': len(projects),
            'projects_with_poles': projects_with_poles,
            'total_poles_extracted': len(all_poles),
            'status_breakdown': {
                'planted': len(planted),
                'surveyed': len(surveyed),
                'unknown': len(unknown)
            },
            'projects': [
                {
                    'name': p['name'],
                    'id': p['id'],
                    'pole_count': len([pole for pole in all_poles if pole['project_id'] == p['id']])
                }
                for p in projects
            ],
            'field_variations_found': list(set(
                p['pole_plant_field'] for p in all_poles if p['pole_plant_field']
            ))
        }

        # Save results
        print("=" * 80)
        print("💾 Saving Results")
        print("=" * 80)
        save_extraction_results(all_poles, summary)

        # Print summary
        print()
        print("=" * 80)
        print("📊 EXTRACTION SUMMARY")
        print("=" * 80)
        print(f"Total Projects Scanned:    {summary['total_projects_scanned']}")
        print(f"Projects with Poles:       {summary['projects_with_poles']}")
        print(f"Total Poles Extracted:     {summary['total_poles_extracted']}")
        print()
        print("Status Breakdown:")
        print(f"  🟢 Planted:               {len(planted)}")
        print(f"  🔵 Surveyed (not planted): {len(surveyed)}")
        print(f"  ⚪ Unknown:                {len(unknown)}")
        print()

        if summary['field_variations_found']:
            print("PolePlant Field Variations Found:")
            for field in summary['field_variations_found']:
                print(f"  - {field}")
            print()

        print("=" * 80)
        print("✅ Extraction Complete!")
        print("=" * 80)
        print()
        print("Next Step: Run consolidate_poles.py to merge duplicates")
        print()

        # Close connection
        conn.close()

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
