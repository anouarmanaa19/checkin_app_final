#!/usr/bin/env python3
"""
Clean up duplicate bookings created before migration
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.models import Reservation
from django.db.models import Count

def cleanup_duplicates():
    print("🧹 CLEANING UP DUPLICATE BOOKINGS")
    print("="*50)
    
    # Find duplicates by reservation_id + room_name + dates
    print("📋 Looking for duplicates...")
    
    # Get all reservations from webhooks (those with calendar_event_id starting with 'webhook_')
    webhook_reservations = Reservation.objects.filter(
        calendar_event_id__startswith='webhook_'
    ).order_by('reservation_id', 'room_name', 'dtstart', '-created_at')
    
    print(f"Found {webhook_reservations.count()} webhook reservations")
    
    # Group by reservation_id + room_name + dates to find duplicates
    seen_combinations = set()
    duplicates_to_delete = []
    
    for reservation in webhook_reservations:
        combination = (
            reservation.reservation_id,
            reservation.room_name,
            reservation.dtstart.date(),
            reservation.dtend.date()
        )
        
        if combination in seen_combinations:
            # This is a duplicate - mark for deletion
            duplicates_to_delete.append(reservation)
            print(f"❌ Duplicate found: {reservation.id} - {reservation.reservation_id} - {reservation.room_name} ({reservation.dtstart.date()})")
        else:
            # This is the first occurrence - keep it
            seen_combinations.add(combination)
            print(f"✅ Keep: {reservation.id} - {reservation.reservation_id} - {reservation.room_name} ({reservation.dtstart.date()})")
    
    print(f"\n📊 Summary:")
    print(f"   Total webhook reservations: {webhook_reservations.count()}")
    print(f"   Unique combinations: {len(seen_combinations)}")
    print(f"   Duplicates to delete: {len(duplicates_to_delete)}")
    
    if duplicates_to_delete:
        confirm = input(f"\n⚠️  Delete {len(duplicates_to_delete)} duplicate reservations? (y/N): ")
        if confirm.lower() == 'y':
            for duplicate in duplicates_to_delete:
                print(f"🗑️  Deleting: {duplicate.id} - {duplicate.reservation_id} - {duplicate.room_name}")
                duplicate.delete()
            print(f"✅ Deleted {len(duplicates_to_delete)} duplicates")
        else:
            print("❌ Cleanup cancelled")
    else:
        print("✅ No duplicates found!")
    
    print("\n" + "="*50)
    print("Cleanup completed!")

if __name__ == "__main__":
    cleanup_duplicates()
