#!/usr/bin/env python
"""
Standalone script to sync calendar data with database
Run this from the project root directory
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import run_calendar_sync

if __name__ == '__main__':
    print("🔄 Starting calendar synchronization...")
    try:
        stats = run_calendar_sync()
        print(f"\n✅ Sync completed successfully!")
        print(f"   📊 Statistics:")
        print(f"   • Created: {stats['created']} reservations")
        print(f"   • Updated: {stats['updated']} reservations") 
        print(f"   • Cancelled: {stats['cancelled']} reservations")
        print(f"   • Cleaned up: {stats['cleaned_up']} old records")
    except Exception as e:
        print(f"❌ Sync failed: {e}")
        sys.exit(1)