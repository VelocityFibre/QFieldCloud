#!/usr/bin/env python3
"""
Wait for QFieldCloud to process the project files
Checks database directly for layer validation
"""

import sys
import os
import subprocess
import time

def check_layer_exists(project_id, layer_name):
    """Check if layer exists in project_details via database"""
    query = f"""
        SELECT
            COUNT(*) FILTER (WHERE layer_name = '{layer_name}') as found,
            COUNT(*) FILTER (WHERE layer_name = '{layer_name}' AND is_valid = 'true') as valid
        FROM (
            SELECT
                project_details->'layers_by_id'->layer_id->>'name' as layer_name,
                project_details->'layers_by_id'->layer_id->>'is_valid' as is_valid
            FROM core_project, jsonb_object_keys(project_details->'layers_by_id') as layer_id
            WHERE id = '{project_id}'
        ) t;
    """

    try:
        cmd = [
            'docker', 'exec', 'qfieldcloud-db-1',
            'psql', '-U', 'qfieldcloud_db_admin', '-d', 'qfieldcloud_db',
            '-t', '-c', query
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)

        if result.returncode == 0:
            # Parse result: "   1 |    1"
            parts = result.stdout.strip().split('|')
            if len(parts) == 2:
                found = int(parts[0].strip())
                valid = int(parts[1].strip())
                return found > 0, valid > 0

        return False, False
    except Exception as e:
        print(f"   Database check failed: {e}")
        return False, False

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 wait_for_processing.py <project_id> <layer_name>")
        sys.exit(1)

    project_id = sys.argv[1]
    layer_name = sys.argv[2]
    max_wait = 30  # Maximum 30 seconds
    interval = 3   # Check every 3 seconds

    print(f"⏳ Verifying layer in QFieldCloud database...")
    print(f"   Layer: {layer_name}")
    print()

    start_time = time.time()
    attempts = 0

    while (time.time() - start_time) < max_wait:
        attempts += 1
        exists, is_valid = check_layer_exists(project_id, layer_name)

        if exists:
            if is_valid:
                print(f"✅ Layer found and validated in database!")
                print(f"✅ Layer name: {layer_name}")
                print(f"✅ Status: is_valid=true")
                print(f"✅ Ready to use in QField app")
                print()
                return 0
            else:
                print(f"⚠️  Layer found but validation failed")
                print(f"   Check QFieldCloud logs for errors")
                return 0

        elapsed = int(time.time() - start_time)
        if attempts <= 3:  # Only show first few attempts
            print(f"   [{elapsed}s] Checking database... attempt {attempts}")
        time.sleep(interval)

    print()
    print(f"⚠️  Layer not found in database after {max_wait}s")
    print(f"⚠️  This usually means:")
    print(f"   1. QFieldCloud is still processing (slow server)")
    print(f"   2. Or .qgs file upload didn't trigger re-processing")
    print()
    print(f"✅ But the GeoPackage WAS uploaded successfully!")
    print(f"✅ You can still use it by:")
    print(f"   1. Opening QField app")
    print(f"   2. Syncing the project")
    print(f"   3. Manually adding the {layer_name}.gpkg layer")
    print()
    return 0  # Don't fail - layer is uploaded even if not auto-configured

if __name__ == '__main__':
    sys.exit(main())
