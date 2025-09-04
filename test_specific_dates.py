#!/usr/bin/env python3
"""
Test script for specific date scenario from user
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import process_webhook_update
from reservations.models import Reservation

def test_specific_dates():
    print("🧪 TESTING SPECIFIC DATE SCENARIO")
    print("="*60)
    
    reservation_id = "R_5096600"  # New test ID
    room_name = "Room Three"
    
    print(f"📋 Testing reservation {reservation_id} - {room_name}")
    print("-" * 50)
    
    # First booking: 18-12-2025 to 18-12-2025 (same day)
    print("\n🎯 BOOKING 1: 18-12-2025 to 18-12-2025 (same day)")
    booking1_webhook = {
        "{\"reservation_id\":5096600,\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Jane\",\"surname\":\"Smith\",\"full_name\":\"Jane Smith\",\"email\":\"jane.smith@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643401,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Three\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-18\",\"nights\":1,\"booking_cost\":135.0,\"rate_type\":\"Day Rate\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Three\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success1 = process_webhook_update(booking1_webhook)
    print(f"📋 Booking 1 result: {'✅ SUCCESS' if success1 else '❌ FAILED'}")
    
    # Check first booking
    first_bookings = Reservation.objects.filter(reservation_id=reservation_id)
    print(f"📊 Bookings after first attempt: {first_bookings.count()}")
    for booking in first_bookings:
        print(f"   - {booking.dtstart.date()} to {booking.dtend.date()} | Status: {booking.status}")
    
    # Second booking: 28-12-2025 to 30-12-2025 (multi-day)
    print(f"\n🎯 BOOKING 2: 28-12-2025 to 30-12-2025 (multi-day)")
    booking2_webhook = {
        "{\"reservation_id\":5096600,\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":250.0,\"total_before_payments\":250.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":250.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Jane\",\"surname\":\"Smith\",\"full_name\":\"Jane Smith\",\"email\":\"jane.smith@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643402,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Three\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-28\",\"leaving\":\"2025-12-30\",\"nights\":2,\"booking_cost\":250.0,\"rate_type\":\"Holiday Rate\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room Three\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success2 = process_webhook_update(booking2_webhook)
    print(f"📋 Booking 2 result: {'✅ SUCCESS' if success2 else '❌ FAILED'}")
    
    # Check final results
    print(f"\n📊 FINAL RESULTS:")
    final_bookings = Reservation.objects.filter(reservation_id=reservation_id).order_by('dtstart')
    print(f"📋 Total bookings found: {final_bookings.count()}")
    
    for i, booking in enumerate(final_bookings, 1):
        print(f"   {i}. {booking.dtstart.date()} to {booking.dtend.date()}")
        print(f"      Room: {booking.room_name}")
        print(f"      Rate: {booking.rate_type}")
        print(f"      Price: £{booking.price}")
        print(f"      Status: {booking.status}")
        print(f"      Nights: {booking.nights}")
        print()
    
    # Analysis
    print(f"📈 ANALYSIS:")
    if final_bookings.count() == 2:
        print(f"🎉 SUCCESS: Both bookings created correctly!")
        booking1 = final_bookings.filter(dtstart__date='2025-12-18').first()
        booking2 = final_bookings.filter(dtstart__date='2025-12-28').first()
        
        if booking1 and booking2:
            print(f"   ✅ Booking 1: {booking1.dtstart.date()} (same day checkout)")
            print(f"   ✅ Booking 2: {booking2.dtstart.date()} to {booking2.dtend.date()} (multi-day)")
        else:
            print(f"❌ Dates don't match expected values")
    elif final_bookings.count() == 1:
        print(f"❌ PROBLEM: Only one booking found")
        booking = final_bookings.first()
        print(f"   Existing: {booking.dtstart.date()} to {booking.dtend.date()}")
        if success1 and not success2:
            print(f"   → Second booking failed")
        elif not success1 and success2:
            print(f"   → First booking failed or was overwritten")
    else:
        print(f"❌ UNEXPECTED: {final_bookings.count()} bookings found")
    
    print("\n" + "="*60)
    print("Test completed!")

if __name__ == "__main__":
    test_specific_dates()
