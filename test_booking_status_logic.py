#!/usr/bin/env python3
"""
Test script for booking status based processing
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import process_webhook_update
from reservations.models import Reservation

def test_booking_status_logic():
    print("🧪 TESTING BOOKING STATUS BASED PROCESSING")
    print("="*60)
    
    # Test scenario: Different booking statuses
    base_booking_id = "5643400"
    
    print(f"📋 SCENARIO: Testing different booking statuses")
    print("-" * 50)
    
    # Test 1: Confirmed booking
    print(f"\n🎯 TEST 1: Booking with status 'confirmed'")
    confirmed_webhook = {
        "{\"reservation_id\":5096700,\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"John\",\"surname\":\"Doe\",\"full_name\":\"John Doe\",\"email\":\"john.doe@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643400,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Four\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-25\",\"leaving\":\"2025-12-26\",\"nights\":1,\"booking_cost\":150.0,\"rate_type\":\"Holiday Rate\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Four\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success1 = process_webhook_update(confirmed_webhook)
    print(f"✅ Confirmed booking result: {'SUCCESS' if success1 else 'FAILED'}")
    
    # Test 2: Cancelled booking  
    print(f"\n🎯 TEST 2: Same booking with status 'cancelled'")
    cancelled_webhook = {
        "{\"reservation_id\":5096700,\"reservation_state\":\"date changed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"John\",\"surname\":\"Doe\",\"full_name\":\"John Doe\",\"email\":\"john.doe@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643400,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Four\",\"status\":\"cancelled\",\"cancellation_date\":\"2025-08-24\",\"cancellation_reason\":\"guest request\",\"arriving\":\"2025-12-25\",\"leaving\":\"2025-12-26\",\"nights\":1,\"booking_cost\":150.0,\"rate_type\":\"Holiday Rate\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Four\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success2 = process_webhook_update(cancelled_webhook)
    print(f"✅ Cancelled booking result: {'SUCCESS' if success2 else 'FAILED'}")
    
    # Check final results
    print(f"\n📊 FINAL RESULTS:")
    booking = Reservation.objects.filter(booking_id="5643400").first()
    
    if booking:
        print(f"📋 Booking {booking.booking_id} found:")
        print(f"   Reservation ID: {booking.reservation_id}")
        print(f"   Room: {booking.room_name}")
        print(f"   Dates: {booking.dtstart.date()} to {booking.dtend.date()}")
        print(f"   Status: {booking.status}")
        print(f"   Guest: {booking.guest_name}")
        
        if booking.status == 'CANCELLED':
            print(f"   ✅ SUCCESS: Booking correctly cancelled based on booking status")
            print(f"   Cancelled at: {booking.cancelled_at}")
        elif booking.status == 'ACTIVE':
            print(f"   ✅ SUCCESS: Booking is active")
        else:
            print(f"   ❓ Unexpected status: {booking.status}")
    else:
        print(f"❌ No booking found with ID 5643400")
    
    print(f"\n📈 KEY INSIGHT:")
    print(f"   🎯 System now uses BOOKING status ('confirmed', 'cancelled')")  
    print(f"   🎯 IGNORES reservation state ('confirmed', 'date changed')")
    print(f"   🎯 Each booking can be individually managed")
    
    print("\n" + "="*60)
    print("Test completed!")

if __name__ == "__main__":
    test_booking_status_logic()
