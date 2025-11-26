#!/usr/bin/env python3
"""
Poles Consolidation Script - Merge duplicates and prepare for upload
Part of Poles Sync Module v1.0

Consolidates poles from multiple Home projects:
- Merges duplicates within 5m GPS tolerance
- Maintains most recent data when merging
- Creates three categorized layers (planted, surveyed, unknown)
- Generates GeoJSON ready for QFieldCloud upload
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Tuple
from math import radians, cos, sin, asin, sqrt

# Configuration
DATA_DIR = '/home/louisdup/VF/vps/hostinger/qfield/poles-sync-ui/data'
INPUT_FILE = os.path.join(DATA_DIR, 'poles_raw_latest.json')
MERGE_DISTANCE_METERS = 5.0  # 5m GPS tolerance for duplicate detection


def haversine_distance(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees)

    Returns:
        Distance in meters
    """
    # Convert decimal degrees to radians
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371000  # Radius of earth in meters
    return c * r


def are_duplicates(pole1: Dict[str, Any], pole2: Dict[str, Any]) -> bool:
    """Check if two poles are duplicates (within MERGE_DISTANCE_METERS)"""

    coords1 = pole1.get('coordinates', [])
    coords2 = pole2.get('coordinates', [])

    # Need valid coordinates
    if not coords1 or len(coords1) < 2 or not coords2 or len(coords2) < 2:
        return False

    lon1, lat1 = coords1[0], coords1[1]
    lon2, lat2 = coords2[0], coords2[1]

    distance = haversine_distance(lon1, lat1, lon2, lat2)

    return distance <= MERGE_DISTANCE_METERS


def merge_pole_properties(poles: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merge properties from multiple pole instances
    Keeps most recent data and combines source project info
    """

    # Sort by extraction time (most recent first)
    sorted_poles = sorted(
        poles,
        key=lambda p: p.get('extracted_at', ''),
        reverse=True
    )

    # Base on most recent pole
    merged = sorted_poles[0].copy()

    # Combine source project information
    source_projects = []
    for pole in poles:
        source_info = {
            'project_id': pole.get('project_id'),
            'project_name': pole.get('project_name'),
            'pole_layer': pole.get('pole_layer'),
            'extracted_at': pole.get('extracted_at')
        }
        if source_info not in source_projects:
            source_projects.append(source_info)

    merged['source_projects'] = source_projects
    merged['duplicate_count'] = len(poles)
    merged['merged'] = len(poles) > 1

    # If status is unknown but we have better data in duplicates, upgrade status
    if merged['status'] == 'unknown':
        for pole in sorted_poles:
            if pole['status'] in ['planted', 'surveyed']:
                merged['status'] = pole['status']
                merged['pole_plant_value'] = pole['pole_plant_value']
                merged['pole_plant_field'] = pole['pole_plant_field']
                break

    return merged


def consolidate_poles(poles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Consolidate poles by merging duplicates within MERGE_DISTANCE_METERS

    Returns:
        List of consolidated poles
    """

    if not poles:
        return []

    print(f"🔄 Consolidating {len(poles)} poles...")
    print(f"   Merge tolerance: {MERGE_DISTANCE_METERS}m")
    print()

    consolidated = []
    processed = set()

    for i, pole in enumerate(poles):
        if i in processed:
            continue

        # Find all duplicates of this pole
        duplicates = [pole]
        processed.add(i)

        for j, other_pole in enumerate(poles[i+1:], start=i+1):
            if j in processed:
                continue

            if are_duplicates(pole, other_pole):
                duplicates.append(other_pole)
                processed.add(j)

        # Merge duplicates
        if len(duplicates) > 1:
            print(f"  🔀 Found {len(duplicates)} duplicates at coordinates {pole['coordinates'][:2]}")
            merged_pole = merge_pole_properties(duplicates)
        else:
            merged_pole = pole.copy()
            merged_pole['source_projects'] = [{
                'project_id': pole.get('project_id'),
                'project_name': pole.get('project_name'),
                'pole_layer': pole.get('pole_layer'),
                'extracted_at': pole.get('extracted_at')
            }]
            merged_pole['duplicate_count'] = 1
            merged_pole['merged'] = False

        consolidated.append(merged_pole)

    print()
    print(f"✅ Consolidated to {len(consolidated)} unique poles")
    print(f"   Merged: {len(poles) - len(consolidated)} duplicates")
    print()

    return consolidated


def create_geojson_layers(poles: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Create three GeoJSON layers categorized by status

    Returns:
        Dictionary with 'planted', 'surveyed', and 'unknown' GeoJSON objects
    """

    layers = {
        'planted': {
            'type': 'FeatureCollection',
            'features': [],
            'name': 'Poles_Planted',
            'description': 'Planted poles (PolePlant = Yes)'
        },
        'surveyed': {
            'type': 'FeatureCollection',
            'features': [],
            'name': 'Poles_Surveyed',
            'description': 'Surveyed poles not yet planted (PolePlant = No)'
        },
        'unknown': {
            'type': 'FeatureCollection',
            'features': [],
            'name': 'Poles_Unknown',
            'description': 'Poles with unknown status (PolePlant = NULL)'
        }
    }

    for pole in poles:
        status = pole.get('status', 'unknown')

        # Create GeoJSON feature
        feature = {
            'type': 'Feature',
            'geometry': pole['geometry'],
            'properties': {
                # Original properties
                **pole.get('properties', {}),

                # Consolidation metadata
                'pole_status': status,
                'duplicate_count': pole.get('duplicate_count', 1),
                'merged': pole.get('merged', False),
                'source_project_count': len(pole.get('source_projects', [])),
                'primary_project': pole.get('project_name', 'Unknown'),

                # Source project details (as JSON string)
                'source_projects_json': json.dumps(pole.get('source_projects', [])),

                # Timestamps
                'consolidated_at': datetime.utcnow().isoformat()
            }
        }

        # Add to appropriate layer
        layers[status]['features'].append(feature)

    return layers


def save_consolidated_data(layers: Dict[str, Dict[str, Any]], summary: Dict[str, Any]):
    """Save consolidated data to files"""

    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')

    # Save each layer as separate GeoJSON
    for status, layer in layers.items():
        layer_file = os.path.join(DATA_DIR, f'poles_{status}_{timestamp}.geojson')
        with open(layer_file, 'w') as f:
            json.dump(layer, f, indent=2)
        print(f"✅ Saved {status} layer: {layer_file}")

        # Also save as "latest" for upload script
        latest_file = os.path.join(DATA_DIR, f'poles_{status}_latest.geojson')
        with open(latest_file, 'w') as f:
            json.dump(layer, f, indent=2)

    # Save combined file (all layers)
    combined = {
        'type': 'FeatureCollectionGroup',
        'layers': layers,
        'metadata': summary
    }
    combined_file = os.path.join(DATA_DIR, f'poles_combined_{timestamp}.json')
    with open(combined_file, 'w') as f:
        json.dump(combined, f, indent=2)
    print(f"✅ Saved combined file: {combined_file}")

    # Save latest combined
    latest_combined = os.path.join(DATA_DIR, 'poles_combined_latest.json')
    with open(latest_combined, 'w') as f:
        json.dump(combined, f, indent=2)

    # Save summary
    summary_file = os.path.join(DATA_DIR, f'consolidation_summary_{timestamp}.json')
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"✅ Saved summary: {summary_file}")


def main():
    """Main consolidation process"""
    print("=" * 80)
    print("🔄 Poles Consolidation Script v1.0")
    print("=" * 80)
    print()

    try:
        # Check input file exists
        if not os.path.exists(INPUT_FILE):
            print(f"❌ Input file not found: {INPUT_FILE}")
            print("   Run extract_poles.py first!")
            return 1

        # Load raw poles data
        print(f"📂 Loading raw poles data...")
        with open(INPUT_FILE, 'r') as f:
            raw_poles = json.load(f)

        print(f"✅ Loaded {len(raw_poles)} raw poles")
        print()

        # Consolidate (merge duplicates)
        consolidated_poles = consolidate_poles(raw_poles)

        # Create categorized GeoJSON layers
        print("📊 Creating categorized layers...")
        layers = create_geojson_layers(consolidated_poles)

        # Calculate summary statistics
        summary = {
            'consolidation_date': datetime.utcnow().isoformat(),
            'input_poles': len(raw_poles),
            'output_poles': len(consolidated_poles),
            'duplicates_merged': len(raw_poles) - len(consolidated_poles),
            'merge_distance_meters': MERGE_DISTANCE_METERS,
            'layers': {
                'planted': {
                    'count': len(layers['planted']['features']),
                    'name': layers['planted']['name']
                },
                'surveyed': {
                    'count': len(layers['surveyed']['features']),
                    'name': layers['surveyed']['name']
                },
                'unknown': {
                    'count': len(layers['unknown']['features']),
                    'name': layers['unknown']['name']
                }
            }
        }

        # Save results
        print()
        print("=" * 80)
        print("💾 Saving Results")
        print("=" * 80)
        save_consolidated_data(layers, summary)

        # Print summary
        print()
        print("=" * 80)
        print("📊 CONSOLIDATION SUMMARY")
        print("=" * 80)
        print(f"Input Poles:              {summary['input_poles']}")
        print(f"Output Poles:             {summary['output_poles']}")
        print(f"Duplicates Merged:        {summary['duplicates_merged']}")
        print(f"Merge Tolerance:          {MERGE_DISTANCE_METERS}m")
        print()
        print("Categorized Layers:")
        print(f"  🟢 Planted:              {summary['layers']['planted']['count']}")
        print(f"  🔵 Surveyed:             {summary['layers']['surveyed']['count']}")
        print(f"  ⚪ Unknown:               {summary['layers']['unknown']['count']}")
        print()
        print("=" * 80)
        print("✅ Consolidation Complete!")
        print("=" * 80)
        print()
        print("Next Step: Run upload_poles.py to upload to QFieldCloud")
        print()

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
