#!/usr/bin/env python
"""
Standalone script for direct calendar synchronization
Downloads calendar directly from ICS URL and syncs to database
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.direct_calendar_sync import run_direct_calendar_sync


def main():
    """Main entry point"""
    print("🚀 Starting direct calendar synchronization...")
    print("📥 This will download fresh data directly from your calendar URL")
    
    try:
        # Run the direct sync
        stats = run_direct_calendar_sync()
        
        # Print summary
        total_changes = stats['created'] + stats['updated'] + stats['cancelled']
        
        if total_changes > 0:
            print(f"\n🎉 Successfully processed {total_changes} changes!")
        else:
            print(f"\n✨ Database is up to date - no changes needed.")
        
        if stats['errors'] > 0:
            print(f"⚠️ Note: {stats['errors']} events had parsing issues")
            
        return 0
        
    except Exception as e:
        print(f"❌ Direct calendar sync failed: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())