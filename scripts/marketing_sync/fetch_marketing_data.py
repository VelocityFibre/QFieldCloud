#!/usr/bin/env python3
"""
Marketing Sync - Fetch Data
Queries FibreFlow database for marketing activations with GPS coordinates
"""

import os
import sys
import json
import psycopg2
from datetime import datetime

# Database connection (FibreFlow Neon database)
DB_CONFIG = {
    'host': 'ep-dry-night-a9qyh4sj-pooler.gwc.azure.neon.tech',
    'port': 5432,
    'database': 'neondb',
    'user': 'neondb_owner',
    'password': 'npg_aRNLhZc1G2CD',
    'sslmode': 'require'
}

def fetch_marketing_data(sync_date):
    """
    Fetch marketing activations for a specific date with GPS coordinates

    Args:
        sync_date: Date string in YYYY-MM-DD format

    Returns:
        List of marketing activations with GPS data
    """
    print(f"Connecting to FibreFlow database...")

    try:
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            database=DB_CONFIG['database'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            sslmode=DB_CONFIG['sslmode']
        )

        cursor = conn.cursor()

        # Query marketing activations with GPS data for the specified date
        query = """
            SELECT
                ma.drop_number,
                ma.whatsapp_message_date,
                ma.submitted_by,
                ma.user_name,
                ma.is_valid,
                ma.validation_message,
                ma.created_at,
                op.latitude,
                op.longitude
            FROM marketing_activations ma
            LEFT JOIN onemap_properties op ON ma.drop_number = op.drop_number
            WHERE DATE(ma.whatsapp_message_date AT TIME ZONE 'Africa/Johannesburg') = %s
              AND ma.is_valid = true
              AND op.latitude IS NOT NULL
              AND op.longitude IS NOT NULL
            ORDER BY ma.whatsapp_message_date DESC
        """

        print(f"Querying marketing activations for date: {sync_date}")
        cursor.execute(query, (sync_date,))

        results = cursor.fetchall()

        # Convert to list of dictionaries
        marketing_data = []
        for row in results:
            marketing_data.append({
                'drop_number': row[0],
                'whatsapp_message_date': row[1].isoformat() if row[1] else None,
                'submitted_by': row[2],
                'user_name': row[3],
                'is_valid': row[4],
                'validation_message': row[5],
                'created_at': row[6].isoformat() if row[6] else None,
                'latitude': float(row[7]) if row[7] else None,
                'longitude': float(row[8]) if row[8] else None
            })

        cursor.close()
        conn.close()

        print(f"✅ Total: {len(marketing_data)} activations")
        print(f"✅ Valid: {len(marketing_data)} (all filtered for valid=true)")
        print(f"✅ With GPS: {len(marketing_data)} (all filtered for GPS data)")

        return marketing_data

    except Exception as e:
        print(f"❌ Error fetching marketing data: {str(e)}")
        sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 fetch_marketing_data.py YYYY-MM-DD")
        sys.exit(1)

    sync_date = sys.argv[1]

    # Validate date format
    try:
        datetime.strptime(sync_date, '%Y-%m-%d')
    except ValueError:
        print("❌ Invalid date format. Use YYYY-MM-DD")
        sys.exit(1)

    print(f"=" * 60)
    print(f"Marketing Sync - Fetch Data")
    print(f"Date: {sync_date}")
    print(f"=" * 60)

    # Fetch data
    marketing_data = fetch_marketing_data(sync_date)

    # Save to JSON file
    data_dir = os.environ.get('MARKETING_DATA_DIR', '/root/marketing_sync/data')
    os.makedirs(data_dir, exist_ok=True)

    output_file = os.path.join(data_dir, f'marketing_{sync_date}.json')

    with open(output_file, 'w') as f:
        json.dump(marketing_data, f, indent=2)

    print(f"✅ Data saved to: {output_file}")
    print(f"✅ Ready for layer creation")

if __name__ == '__main__':
    main()
