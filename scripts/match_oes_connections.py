#!/usr/bin/env python3
"""
Match OES Report with Home Connections
Filters Home Connections to only include those in the OES report
Output: CSV with Drop Number, Latitude, Longitude for matched connections
"""

import os
import sys
import pandas as pd
from datetime import datetime
from pathlib import Path

# Input/Output configuration
DATA_DIR = Path(__file__).parent.parent / 'data'
OES_REPORTS_DIR = DATA_DIR / 'oes_reports'
HOME_CONNECTIONS_FILE = DATA_DIR / 'home_connections' / 'home_connections_all.csv'
OUTPUT_DIR = DATA_DIR / 'matched_connections'

# OES report file (can be latest or dated)
OES_REPORT_FILE = OES_REPORTS_DIR / 'oes_report_latest.csv'


def find_oes_report():
    """Find the most recent OES report"""
    if OES_REPORT_FILE.exists():
        return OES_REPORT_FILE

    # Try to find xlsx file
    xlsx_files = list(OES_REPORTS_DIR.glob('*.xlsx'))
    if xlsx_files:
        # Use most recent
        xlsx_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return xlsx_files[0]

    # Try dated CSV files
    csv_files = list(OES_REPORTS_DIR.glob('oes_report_*.csv'))
    if csv_files:
        csv_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return csv_files[0]

    return None


def read_oes_report(file_path):
    """Read OES report (supports CSV and Excel)"""
    try:
        if file_path.suffix == '.csv':
            df = pd.read_csv(file_path)
        elif file_path.suffix in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
        else:
            print(f"❌ Unsupported file format: {file_path.suffix}")
            return None

        print(f"✅ Read OES report: {file_path.name}")
        print(f"   Total connections: {len(df)}")

        # Check for required column
        if 'Drop Number' not in df.columns:
            print(f"❌ 'Drop Number' column not found in OES report")
            print(f"   Available columns: {list(df.columns)}")
            return None

        # Show sample
        print(f"\n📋 OES Report sample:")
        print(df[['Drop Number']].head(5).to_string(index=False))

        return df

    except Exception as e:
        print(f"❌ Failed to read OES report: {e}")
        return None


def read_home_connections():
    """Read Home Connections CSV"""
    try:
        if not HOME_CONNECTIONS_FILE.exists():
            print(f"❌ Home Connections file not found: {HOME_CONNECTIONS_FILE}")
            print(f"   Run 'extract_home_connections.py' first to generate this file")
            return None

        df = pd.read_csv(HOME_CONNECTIONS_FILE)
        print(f"\n✅ Read Home Connections: {HOME_CONNECTIONS_FILE.name}")
        print(f"   Total connections: {len(df)}")

        # Check required columns
        required_cols = ['Drop Number', 'Latitude', 'Longitude']
        missing_cols = [col for col in required_cols if col not in df.columns]

        if missing_cols:
            print(f"❌ Missing columns in Home Connections: {missing_cols}")
            print(f"   Available columns: {list(df.columns)}")
            return None

        # Show sample
        print(f"\n📋 Home Connections sample:")
        print(df[required_cols].head(5).to_string(index=False))

        return df

    except Exception as e:
        print(f"❌ Failed to read Home Connections: {e}")
        return None


def match_connections(oes_df, home_df):
    """Match OES report with Home Connections"""
    print("\n" + "=" * 70)
    print("🔍 Matching OES Report with Home Connections")
    print("=" * 70)

    # Clean Drop Numbers (remove whitespace, convert to string)
    oes_df['Drop Number'] = oes_df['Drop Number'].astype(str).str.strip()
    home_df['Drop Number'] = home_df['Drop Number'].astype(str).str.strip()

    # Perform inner join on Drop Number
    matched_df = home_df.merge(
        oes_df[['Drop Number']],
        on='Drop Number',
        how='inner'
    )

    # Find unmatched OES connections
    unmatched_oes_df = oes_df[~oes_df['Drop Number'].isin(matched_df['Drop Number'])].copy()

    # Calculate match rate
    match_rate = (len(matched_df) / len(oes_df) * 100) if len(oes_df) > 0 else 0

    # Stats
    print(f"\n📊 Matching Results:")
    print(f"   OES Report connections: {len(oes_df)}")
    print(f"   Home Connections total: {len(home_df)}")
    print(f"   Matched connections: {len(matched_df)}")
    print(f"   Match rate: {match_rate:.1f}%")
    print(f"   Unmatched (OES only): {len(unmatched_oes_df)}")
    print(f"   Unmatched (Home only): {len(home_df) - len(matched_df)}")

    # Check for duplicates
    duplicates = matched_df['Drop Number'].duplicated().sum()
    if duplicates > 0:
        print(f"   ⚠️  Duplicate Drop Numbers: {duplicates}")

    return matched_df, unmatched_oes_df, match_rate


def save_matched_connections(matched_df, oes_report_name, match_rate):
    """Save matched connections to CSV"""
    # Generate output filename with timestamp
    timestamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
    output_file = OUTPUT_DIR / f'matched_connections_{timestamp}.csv'

    # Also save as 'latest'
    latest_file = OUTPUT_DIR / 'matched_connections_latest.csv'

    # Select only required columns
    output_df = matched_df[['Drop Number', 'Latitude', 'Longitude']].copy()

    # Sort by Drop Number
    output_df = output_df.sort_values('Drop Number')

    # Save files
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_df.to_csv(output_file, index=False)
    output_df.to_csv(latest_file, index=False)

    print("\n" + "=" * 70)
    print("✅ Matched Connections Saved")
    print("=" * 70)
    print(f"   Output file: {output_file}")
    print(f"   Latest file: {latest_file}")
    print(f"   Total rows: {len(output_df)}")
    print(f"   Match rate: {match_rate:.1f}%")
    print(f"   Columns: Drop Number, Latitude, Longitude")

    # Show sample
    print(f"\n📋 Sample output:")
    print(output_df.head(10).to_string(index=False))

    # Save metadata
    metadata_file = OUTPUT_DIR / f'matched_connections_{timestamp}_metadata.txt'
    with open(metadata_file, 'w') as f:
        f.write(f"OES Sync Automation - Matched Connections\n")
        f.write(f"{'=' * 60}\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"OES Report: {oes_report_name}\n")
        f.write(f"Match Rate: {match_rate:.1f}%\n\n")
        f.write(f"Statistics:\n")
        f.write(f"  - Matched connections: {len(output_df)}\n")
        f.write(f"  - Output file: {output_file.name}\n")

    print(f"   Metadata: {metadata_file}")

    return output_file


def save_unmatched_connections(unmatched_df, oes_report_name):
    """Save unmatched OES connections to review file"""
    if unmatched_df.empty:
        print("\n✅ All OES connections matched! No review file needed.")
        return None

    # Generate output filename with timestamp
    timestamp = datetime.now().strftime('%Y-%m-%d_%H%M%S')
    output_file = OUTPUT_DIR / f'unmatched_oes_{timestamp}.csv'

    # Also save as 'latest'
    latest_file = OUTPUT_DIR / 'unmatched_oes_latest.csv'

    # Sort by Drop Number
    unmatched_df = unmatched_df.sort_values('Drop Number')

    # Save files
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    unmatched_df.to_csv(output_file, index=False)
    unmatched_df.to_csv(latest_file, index=False)

    print("\n" + "=" * 70)
    print("📋 Unmatched OES Connections Saved (Review Required)")
    print("=" * 70)
    print(f"   Output file: {output_file}")
    print(f"   Latest file: {latest_file}")
    print(f"   Total unmatched: {len(unmatched_df)}")
    print(f"   Columns: {', '.join(unmatched_df.columns)}")

    # Show sample
    print(f"\n📋 Sample unmatched connections:")
    print(unmatched_df.head(10).to_string(index=False))

    print(f"\n💡 Action required:")
    print(f"   - Review {output_file.name}")
    print(f"   - Check for typos in Drop Numbers")
    print(f"   - Add missing connections to QField projects")
    print(f"   - Re-run sync after corrections")

    return output_file


def main():
    """Main matching process"""
    print("=" * 70)
    print("🔄 OES Report Matching Automation")
    print("=" * 70)

    # Find OES report
    print(f"\n📂 Looking for OES report in: {OES_REPORTS_DIR}")
    oes_file = find_oes_report()

    if not oes_file:
        print(f"\n❌ No OES report found!")
        print(f"   Place OES report in: {OES_REPORTS_DIR}")
        print(f"   Supported formats: .csv, .xlsx")
        print(f"   Filename: oes_report_latest.csv (or dated files)")
        sys.exit(1)

    # Read OES report
    oes_df = read_oes_report(oes_file)
    if oes_df is None:
        sys.exit(1)

    # Read Home Connections
    home_df = read_home_connections()
    if home_df is None:
        sys.exit(1)

    # Match connections
    matched_df, unmatched_oes_df, match_rate = match_connections(oes_df, home_df)

    if matched_df.empty:
        print("\n❌ No matches found!")
        print("   Check that Drop Numbers in both files use the same format")
        sys.exit(1)

    # Save matched results
    output_file = save_matched_connections(matched_df, oes_file.name, match_rate)

    # Save unmatched OES connections for review
    unmatched_file = save_unmatched_connections(unmatched_oes_df, oes_file.name)

    print("\n✅ Matching complete!")
    print(f"\n💡 Next steps:")
    print(f"   - Review matched output: {output_file}")
    if unmatched_file:
        print(f"   - Review unmatched connections: {unmatched_file}")
    print(f"   - Use for automation workflow")

    return output_file


if __name__ == '__main__':
    try:
        output_file = main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Matching failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
