#!/usr/bin/env python
"""
Combined script to extract calendar data and sync with database
Run this from the project root directory
"""

import os
import sys
import subprocess
import django

def run_extraction():
    """Run the calendar extraction script"""
    print("📅 Step 1: Extracting calendar data...")
    try:
        result = subprocess.run(['python', 'calendar_fetch.py'], 
                              capture_output=True, text=True, cwd='.')
        
        if result.returncode == 0:
            print("✅ Calendar extraction completed")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print(f"❌ Calendar extraction failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error running calendar extraction: {e}")
        return False

def run_sync():
    """Run the database sync"""
    print("\n💾 Step 2: Syncing with database...")
    
    # Setup Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
    django.setup()
    
    from reservations.services.calendar_processor import run_calendar_sync
    
    try:
        stats = run_calendar_sync()
        print(f"\n✅ Database sync completed!")
        print(f"   📊 Statistics:")
        print(f"   • Created: {stats['created']} reservations")
        print(f"   • Updated: {stats['updated']} reservations") 
        print(f"   • Cancelled: {stats['cancelled']} reservations")
        print(f"   • Cleaned up: {stats['cleaned_up']} old records")
        return True
    except Exception as e:
        print(f"❌ Database sync failed: {e}")
        return False

if __name__ == '__main__':
    print("🚀 Starting full calendar synchronization...")
    
    # Step 1: Extract calendar data
    if not run_extraction():
        sys.exit(1)
    
    # Step 2: Sync with database
    if not run_sync():
        sys.exit(1)
    
    print("\n🎉 Full synchronization completed successfully!")