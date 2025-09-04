#!/usr/bin/env python3
"""
Test script for multiple bookings of the same room with different dates
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import process_webhook_update
from reservations.models import Reservation

def test_multi_date_bookings():
    print("🧪 TESTING MULTIPLE BOOKINGS SAME ROOM DIFFERENT DATES")
    print("="*60)
    
    # Test scenario: Same reservation ID, same room, different dates
    reservation_id = "R_5096500"  # New test ID
    room_name = "Room Three"
    
    print(f"📋 SCENARIO: Reservation {reservation_id} books {room_name} for multiple periods")
    print("-" * 50)
    
    # First booking: December 18-19
    print("\n🎯 BOOKING 1: December 18-19")
    booking1_webhook = {
        "{\"reservation_id\":5096500,\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"John\",\"surname\":\"Doe\",\"full_name\":\"John Doe\",\"email\":\"john.doe@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643331,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Three\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-19\",\"nights\":1,\"booking_cost\":135.0,\"rate_type\":\"Early Bird Special\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Three\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success1 = process_webhook_update(booking1_webhook)
    print(f"✅ Booking 1 result: {'SUCCESS' if success1 else 'FAILED'}")
    
    # Second booking: December 20-21 (same room, different dates)
    print("\n🎯 BOOKING 2: December 20-21 (same room, different dates)")
    booking2_webhook = {
        "{\"reservation_id\":5096500,\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":145.0,\"total_before_payments\":145.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":145.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"John\",\"surname\":\"Doe\",\"full_name\":\"John Doe\",\"email\":\"john.doe@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643332,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Three\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-20\",\"leaving\":\"2025-12-21\",\"nights\":1,\"booking_cost\":145.0,\"rate_type\":\"Weekend Rate\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Three\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success2 = process_webhook_update(booking2_webhook)
    print(f"✅ Booking 2 result: {'SUCCESS' if success2 else 'FAILED'}")
    
    # Check results
    print(f"\n📊 RESULTS: Checking database...")
    reservations = Reservation.objects.filter(reservation_id=reservation_id).order_by('dtstart')
    
    print(f"📋 Found {reservations.count()} reservations for {reservation_id}:")
    for i, res in enumerate(reservations, 1):
        print(f"   {i}. {res.room_name}: {res.dtstart.date()} to {res.dtend.date()}")
        print(f"      Rate: {res.rate_type}, Price: £{res.price}, Status: {res.status}")
        print(f"      Guest: {res.guest_name}, Email: {res.email}")
    
    # Verify expectations
    print(f"\n📈 ANALYSIS:")
    if reservations.count() == 2:
        booking1 = reservations.filter(dtstart__date__exact='2025-12-18').first()
        booking2 = reservations.filter(dtstart__date__exact='2025-12-20').first()
        
        if booking1 and booking2:
            print(f"🎉 SUCCESS: Both bookings created correctly!")
            print(f"   ✅ Booking 1: {booking1.dtstart.date()} - {booking1.rate_type}")
            print(f"   ✅ Booking 2: {booking2.dtstart.date()} - {booking2.rate_type}")
            
            if booking1.rate_type != booking2.rate_type:
                print(f"   ✅ Different rates preserved: '{booking1.rate_type}' vs '{booking2.rate_type}'")
            
            if booking1.price != booking2.price:
                print(f"   ✅ Different prices preserved: £{booking1.price} vs £{booking2.price}")
                
        else:
            print(f"❌ ISSUE: Bookings found but dates don't match expected")
    elif reservations.count() == 1:
        print(f"❌ ISSUE: Only one booking found - second booking may have overwritten first")
        booking = reservations.first()
        print(f"   Existing booking: {booking.dtstart.date()} to {booking.dtend.date()}")
    elif reservations.count() == 0:
        print(f"❌ ISSUE: No bookings found - both may have failed")
    else:
        print(f"❓ UNEXPECTED: {reservations.count()} bookings found")
    
    print("\n" + "="*60)
    print("Test completed!")

if __name__ == "__main__":
    test_multi_date_bookings()
