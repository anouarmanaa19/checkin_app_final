#!/usr/bin/env python
"""
Test script for direct calendar sync using local ICS file
This will prove the sync system works with valid calendar data
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from icalendar import Calendar
from reservations.services.direct_calendar_sync import DirectCalendarSyncService


def test_local_calendar_sync():
    """Test calendar sync with local ICS file"""
    
    ics_file = 'test_calendar.ics'
    
    if not os.path.exists(ics_file):
        print(f"❌ Test calendar file not found: {ics_file}")
        return 1
    
    print("🧪 Testing direct calendar sync with local ICS file...")
    print(f"📁 Reading: {ics_file}")
    
    try:
        # Read and parse the local ICS file
        with open(ics_file, 'rb') as f:
            calendar_data = f.read()
        
        # Parse with icalendar
        cal = Calendar.from_ical(calendar_data)
        
        # Extract events
        events = []
        for component in cal.walk():
            if component.name == "VEVENT":
                # Basic event info
                summary = str(component.get('SUMMARY', ''))
                description = str(component.get('DESCRIPTION', ''))
                dtstart = component.get('DTSTART')
                dtend = component.get('DTEND')
                location = str(component.get('LOCATION', ''))
                
                # Parse reservation info from summary
                parts = [p.strip() for p in summary.split(" - ")]
                reservation_id = parts[0] if len(parts) > 0 else None
                room_name = parts[1] if len(parts) > 1 else None
                guest_name = parts[2] if len(parts) > 2 else None
                
                # Parse additional info from description
                import re
                email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', description)
                email = email_match.group() if email_match else ''
                
                # Extract price
                price_match = re.search(r'£(\d+(?:\.\d{2})?)', description)
                from decimal import Decimal
                price = Decimal(price_match.group(1)) if price_match else None
                
                # Extract occupancy
                occupancy_match = re.search(r'(\d+)\s*adults?', description)
                occupancy = f"{occupancy_match.group(1)} adults" if occupancy_match else ''
                
                # Extract rate type
                rate_match = re.search(r'Rate:\s*([^\n\r]+)', description)
                rate_type = rate_match.group(1).strip() if rate_match else ''
                
                # Calculate nights
                if dtstart and dtend:
                    start_dt = dtstart.dt if hasattr(dtstart, 'dt') else dtstart
                    end_dt = dtend.dt if hasattr(dtend, 'dt') else dtend
                    if hasattr(start_dt, 'date') and hasattr(end_dt, 'date'):
                        nights = (end_dt.date() - start_dt.date()).days
                    else:
                        nights = None
                else:
                    nights = None
                
                event_data = {
                    'reservation_id': reservation_id,
                    'guest_name': guest_name,
                    'room_name': room_name,
                    'dtstart': dtstart.dt if hasattr(dtstart, 'dt') else dtstart,
                    'dtend': dtend.dt if hasattr(dtend, 'dt') else dtend,
                    'nights': nights,
                    'location': location,
                    'description': description,
                    'email': email,
                    'occupancy': occupancy,
                    'rate_type': rate_type,
                    'price': price,
                }
                
                events.append(event_data)
                print(f"📅 Parsed: {reservation_id} - {room_name} - {guest_name}")
        
        print(f"\n✅ Successfully parsed {len(events)} events")
        
        # Now process with our sync service
        print("\n🔄 Processing events through sync service...")
        
        # Create sync service instance
        service = DirectCalendarSyncService()
        
        # Process the events directly
        service._process_calendar_events(events)
        service._handle_cancellations()
        service._cleanup_old_data()
        
        # Print results
        service._print_summary()
        
        return 0
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit_code = test_local_calendar_sync()
    exit(exit_code)