#!/usr/bin/env python
"""
Test script to demonstrate multi-room reservation cancellation
Shows how the composite key (reservation_id, room_name) works
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from icalendar import Calendar
from reservations.services.direct_calendar_sync import DirectCalendarSyncService
from reservations.models import Reservation


def test_multiroom_cancellation():
    """Test multi-room reservation handling"""
    
    print("🧪 Testing multi-room reservation cancellation mechanism...")
    print("=" * 60)
    
    # Show current state
    print("📊 Current Database State:")
    active_count = Reservation.objects.filter(status='ACTIVE').count()
    cancelled_count = Reservation.objects.filter(status='CANCELLED').count()
    print(f"   Active: {active_count}, Cancelled: {cancelled_count}")
    
    # Show specific reservations we're testing
    test_reservations = Reservation.objects.filter(
        reservation_id__in=['R_1234567', 'R_9999999', 'R_8888888']
    ).order_by('reservation_id', 'room_name')
    
    print(f"\n📋 Existing Test Reservations:")
    for res in test_reservations:
        print(f"   {res.reservation_id} - {res.room_name} - {res.guest_name} ({res.status})")
    
    # Process new calendar with multi-room booking
    ics_file = 'test_multiroom_calendar.ics'
    
    if not os.path.exists(ics_file):
        print(f"❌ Test calendar file not found: {ics_file}")
        return 1
    
    print(f"\n🔄 Processing new calendar: {ics_file}")
    print("   Expected: R_9999999 gets 2 rooms, R_8888888 gets 1 room")
    print("   Expected: All R_1234567 entries should be cancelled")
    
    try:
        # Read and parse the calendar
        with open(ics_file, 'rb') as f:
            calendar_data = f.read()
        
        cal = Calendar.from_ical(calendar_data)
        
        # Extract events (simplified parsing)
        events = []
        for component in cal.walk():
            if component.name == "VEVENT":
                summary = str(component.get('SUMMARY', ''))
                description = str(component.get('DESCRIPTION', ''))
                dtstart = component.get('DTSTART')
                dtend = component.get('DTEND')
                location = str(component.get('LOCATION', ''))
                
                # Parse reservation info
                parts = [p.strip() for p in summary.split(" - ")]
                reservation_id = parts[0] if len(parts) > 0 else None
                room_name = parts[1] if len(parts) > 1 else None
                guest_name = parts[2] if len(parts) > 2 else None
                
                # Parse email and price
                import re
                email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', description)
                email = email_match.group() if email_match else ''
                
                price_match = re.search(r'£(\d+(?:\.\d{2})?)', description)
                from decimal import Decimal
                price = Decimal(price_match.group(1)) if price_match else None
                
                event_data = {
                    'reservation_id': reservation_id,
                    'guest_name': guest_name,
                    'room_name': room_name,
                    'dtstart': dtstart.dt if hasattr(dtstart, 'dt') else dtstart,
                    'dtend': dtend.dt if hasattr(dtend, 'dt') else dtend,
                    'location': location,
                    'description': description,
                    'email': email,
                    'price': price,
                }
                
                events.append(event_data)
                print(f"   📅 Found: {reservation_id} - {room_name} - {guest_name}")
        
        print(f"\n✅ Parsed {len(events)} events from calendar")
        
        # Process with sync service
        print(f"\n🔄 Running sync with composite key tracking...")
        
        service = DirectCalendarSyncService()
        service._process_calendar_events(events)
        
        # Show what keys were tracked
        print(f"\n🔑 Tracked Keys (reservation_id, room_name):")
        for key in sorted(service.processed_reservation_keys):
            print(f"   {key}")
        
        # Run cancellation detection
        print(f"\n🚫 Running cancellation detection...")
        service._handle_cancellations()
        
        # Show results
        service._print_summary()
        
        # Show final state
        print(f"\n📊 Final Database State:")
        final_active = Reservation.objects.filter(status='ACTIVE').count()
        final_cancelled = Reservation.objects.filter(status='CANCELLED').count()
        print(f"   Active: {final_active}, Cancelled: {final_cancelled}")
        
        # Show specific test results
        print(f"\n📋 Test Reservation Results:")
        final_test_reservations = Reservation.objects.filter(
            reservation_id__in=['R_1234567', 'R_9999999', 'R_8888888']
        ).order_by('reservation_id', 'room_name')
        
        for res in final_test_reservations:
            status_icon = "✅" if res.status == 'ACTIVE' else "❌"
            print(f"   {status_icon} {res.reservation_id} - {res.room_name} - {res.guest_name} ({res.status})")
        
        return 0
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit_code = test_multiroom_cancellation()
    exit(exit_code)