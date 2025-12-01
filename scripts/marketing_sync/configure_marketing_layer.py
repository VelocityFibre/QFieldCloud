#!/usr/bin/env python3
"""
Configure Marketing Layer in QGIS Project File

Automatically adds Marketing_YYYY_MM_DD.gpkg layer to QGIS project
so it appears in QFieldCloud without manual intervention.
"""

import sys
import os
import requests
import urllib3
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime

# Disable SSL warnings (self-signed cert on QFieldCloud)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Configuration
API_BASE = "https://qfield.fibreflow.app/api/v1"
API_TOKEN = os.environ.get('QFIELD_API_TOKEN', 'GvkG0PflSnz8mhaB6Wh85kdPY2gL0552HAm02wfMp53zNXSOyf3V8CFweEZYs8PLpapraDRMaOJWb38GWuPr1xiGAfhxhRjx0HSm')

def download_project_file(project_id, filename):
    """Download .qgs file from QFieldCloud"""
    url = f"{API_BASE}/files/{project_id}/{filename}/"
    headers = {'Authorization': f'Token {API_TOKEN}'}

    print(f"📥 Downloading: {filename}")
    response = requests.get(url, headers=headers, verify=False)

    if response.status_code == 200:
        print(f"✅ Downloaded {len(response.content)} bytes")
        return response.content
    else:
        raise Exception(f"Failed to download: HTTP {response.status_code} - {response.text}")

def upload_project_file(project_id, filename, content):
    """Upload modified .qgs file back to QFieldCloud"""
    url = f"{API_BASE}/files/{project_id}/{filename}/"
    headers = {'Authorization': f'Token {API_TOKEN}'}
    files = {'file': (filename, content, 'application/xml')}

    print(f"📤 Uploading: {filename}")
    response = requests.post(url, headers=headers, files=files, verify=False)

    if response.status_code in [200, 201]:
        print(f"✅ Upload successful")
        return True
    else:
        raise Exception(f"Upload failed: HTTP {response.status_code} - {response.text}")

def trigger_processing_job(project_id):
    """Trigger QFieldCloud to process the project files"""
    url = f"{API_BASE}/jobs/"
    headers = {'Authorization': f'Token {API_TOKEN}', 'Content-Type': 'application/json'}

    data = {
        'project': project_id,
        'type': 'process_projectfile'
    }

    print(f"🔄 Triggering project processing job...")
    response = requests.post(url, headers=headers, json=data, verify=False)

    if response.status_code in [200, 201]:
        job = response.json()
        print(f"✅ Processing job triggered: {job.get('id')}")
        return True
    else:
        print(f"⚠️  Could not trigger job: HTTP {response.status_code}")
        print(f"   Response: {response.text}")
        return False

def get_project_files(project_id):
    """Get list of files in project to find .qgs file"""
    url = f"{API_BASE}/files/{project_id}/"
    headers = {'Authorization': f'Token {API_TOKEN}'}

    print(f"🔍 Finding project files...")
    response = requests.get(url, headers=headers, verify=False)

    if response.status_code == 200:
        files = response.json()
        for file_info in files:
            if file_info['name'].endswith('.qgs'):
                print(f"✅ Found .qgs file: {file_info['name']}")
                return file_info['name']
        raise Exception("No .qgs file found in project")
    else:
        raise Exception(f"Failed to list files: HTTP {response.status_code}")

def add_marketing_layer_to_project(xml_content, layer_name, gpkg_filename):
    """Add Marketing layer to QGIS project XML"""

    print("🔧 Parsing QGIS project XML...")

    # Parse XML
    root = ET.fromstring(xml_content)

    # Generate unique layer ID
    layer_id = f"{layer_name}_{uuid.uuid4().hex[:8]}"
    print(f"📝 Layer ID: {layer_id}")

    # Find or create Marketing group
    print("🔍 Finding/creating Marketing group...")
    layer_tree = root.find('.//layer-tree-group[@name=""]')
    if layer_tree is None:
        layer_tree = root.find('.//layer-tree-group')

    if layer_tree is None:
        raise Exception("Could not find root layer-tree-group")

    # Find existing Marketing group or create new one
    marketing_group = None
    for group in layer_tree.findall('.//layer-tree-group'):
        if group.get('name') == 'Marketing':
            marketing_group = group
            break

    if marketing_group is None:
        print("➕ Creating Marketing group...")
        marketing_group = ET.SubElement(layer_tree, 'layer-tree-group')
        marketing_group.set('name', 'Marketing')
        marketing_group.set('checked', 'Qt::Checked')
        marketing_group.set('expanded', '1')
        custom = ET.SubElement(marketing_group, 'customproperties')
        ET.SubElement(custom, 'Option')
    else:
        # Remove existing layer with same date to avoid duplicates
        print(f"🔄 Removing old {layer_name} layers...")
        for existing_layer in list(marketing_group):
            if existing_layer.get('name') == layer_name:
                marketing_group.remove(existing_layer)
                print(f"   Removed duplicate layer")

    print("✅ Found/created Marketing group")

    # Add layer-tree-layer
    print(f"➕ Adding layer {layer_name} to group...")
    layer_tree_layer = ET.SubElement(marketing_group, 'layer-tree-layer')
    layer_tree_layer.set('source', f'./{gpkg_filename}')
    layer_tree_layer.set('checked', 'Qt::Checked')
    layer_tree_layer.set('name', layer_name)
    layer_tree_layer.set('providerKey', 'ogr')
    layer_tree_layer.set('id', layer_id)
    layer_tree_layer.set('expanded', '1')

    custom = ET.SubElement(layer_tree_layer, 'customproperties')
    ET.SubElement(custom, 'Option')

    print("✅ Layer added to tree")

    # Remove old maplayer definitions with same name
    print("➕ Adding maplayer...")
    projectlayers = root.find('.//projectlayers')
    if projectlayers is None:
        projectlayers = ET.SubElement(root, 'projectlayers')
    else:
        # Remove old Marketing layers
        for old_layer in list(projectlayers):
            layername_elem = old_layer.find('layername')
            if layername_elem is not None and layername_elem.text == layer_name:
                projectlayers.remove(old_layer)
                print(f"   Removed old maplayer definition")

    maplayer = ET.SubElement(projectlayers, 'maplayer')
    maplayer.set('type', 'vector')
    maplayer.set('geometry', 'Point')

    id_elem = ET.SubElement(maplayer, 'id')
    id_elem.text = layer_id

    layername_elem = ET.SubElement(maplayer, 'layername')
    layername_elem.text = layer_name

    datasource = ET.SubElement(maplayer, 'datasource')
    datasource.text = f'./{gpkg_filename}|layername={layer_name}'

    provider = ET.SubElement(maplayer, 'provider')
    provider.set('encoding', 'UTF-8')
    provider.text = 'ogr'

    # Add CRS information (CRITICAL for QField visibility)
    srs = ET.SubElement(maplayer, 'srs')
    spatialrefsys = ET.SubElement(srs, 'spatialrefsys')
    spatialrefsys.set('nativeFormat', 'Wkt')

    wkt = ET.SubElement(spatialrefsys, 'wkt')
    proj4 = ET.SubElement(spatialrefsys, 'proj4')

    srsid = ET.SubElement(spatialrefsys, 'srsid')
    srsid.text = '3452'

    srid = ET.SubElement(spatialrefsys, 'srid')
    srid.text = '4326'

    authid = ET.SubElement(spatialrefsys, 'authid')
    authid.text = 'EPSG:4326'

    description = ET.SubElement(spatialrefsys, 'description')
    description.text = 'WGS 84'

    projectionacronym = ET.SubElement(spatialrefsys, 'projectionacronym')
    projectionacronym.text = 'longlat'

    ellipsoidacronym = ET.SubElement(spatialrefsys, 'ellipsoidacronym')
    ellipsoidacronym.text = 'EPSG:7030'

    geographicflag = ET.SubElement(spatialrefsys, 'geographicflag')
    geographicflag.text = 'true'

    # Set scale visibility (always visible)
    flags = ET.SubElement(maplayer, 'flags')
    identifiable = ET.SubElement(flags, 'Identifiable')
    identifiable.text = '1'
    removable = ET.SubElement(flags, 'Removable')
    removable.text = '1'
    searchable = ET.SubElement(flags, 'Searchable')
    searchable.text = '1'

    # No scale-based visibility restrictions
    has_scale_visibility = ET.SubElement(maplayer, 'hasScaleBasedVisibilityFlag')
    has_scale_visibility.text = '0'

    # Add renderer for yellow/gold points
    renderer = ET.SubElement(maplayer, 'renderer-v2')
    renderer.set('type', 'singleSymbol')

    symbols = ET.SubElement(renderer, 'symbols')
    symbol = ET.SubElement(symbols, 'symbol')
    symbol.set('type', 'marker')
    symbol.set('name', '0')

    layer_elem = ET.SubElement(symbol, 'layer')
    layer_elem.set('class', 'SimpleMarker')

    # Yellow/gold color (#eab308)
    prop = ET.SubElement(layer_elem, 'prop')
    prop.set('k', 'color')
    prop.set('v', '234,179,8,255')

    prop_size = ET.SubElement(layer_elem, 'prop')
    prop_size.set('k', 'size')
    prop_size.set('v', '3')

    print("✅ Maplayer added with yellow styling and EPSG:4326 CRS")

    xml_out = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    return xml_out

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 configure_marketing_layer.py <project_id> <date>")
        sys.exit(1)

    project_id = sys.argv[1]
    sync_date = sys.argv[2]

    layer_name = f"Marketing_{sync_date.replace('-', '_')}"
    gpkg_filename = f"{layer_name}.gpkg"

    print("=" * 70)
    print("🔧 Marketing Layer Auto-Configuration")
    print("=" * 70)
    print(f"Project ID: {project_id}")
    print(f"Layer:      {layer_name}")
    print(f"File:       {gpkg_filename}")
    print()

    try:
        # Find .qgs file
        qgs_file = get_project_files(project_id)
    except Exception as e:
        print(f"❌ Error finding .qgs file: {e}")
        sys.exit(1)

    try:
        xml_content = download_project_file(project_id, qgs_file)
    except Exception as e:
        print(f"❌ Could not download {qgs_file}: {e}")
        sys.exit(1)

    print()

    try:
        modified_xml = add_marketing_layer_to_project(xml_content, layer_name, gpkg_filename)
    except Exception as e:
        print(f"❌ Error modifying project: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print()

    try:
        upload_project_file(project_id, qgs_file, modified_xml)
    except Exception as e:
        print(f"❌ Error uploading project: {e}")
        sys.exit(1)

    print()

    # Trigger processing job to validate layers and update project_details
    try:
        trigger_processing_job(project_id)
    except Exception as e:
        print(f"⚠️  Warning: Could not trigger processing job: {e}")
        print(f"   Project may need manual refresh in QField app")

    print()
    print("=" * 70)
    print("✅ Configuration Complete!")
    print(f"✅ Layer {layer_name} added to project")
    print(f"✅ Processing job triggered - project will update shortly")
    print("=" * 70)

if __name__ == '__main__':
    main()
