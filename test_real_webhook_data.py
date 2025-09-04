#!/usr/bin/env python3
"""
Test script for real Make.com webhook data
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import process_webhook_update

def test_real_webhook_data():
    """Test with real Make.com webhook data"""
    
    print("🧪 TESTING REAL MAKE.COM WEBHOOK DATA")
    print("="*60)
    
    # Real webhook data from Make.com
    real_webhook_data = {
        "{\"reservation_id\":5096406,\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Yuliana\",\"surname\":\"Sigar\",\"full_name\":\"Yuliana Sigar\",\"email\":\"jwheathcote@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Three\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-18\",\"nights\":1,\"booking_cost\":135.0,\"rate_type\":\"10% Special Deal\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Three\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    print("📋 Webhook Data:")
    print(f"Reservation ID: 5096406")
    print(f"Guest: Yuliana Sigar")
    print(f"Room: Room Three")
    print(f"Dates: 2025-12-18 to 2025-12-18 (1 night)")
    print(f"Price: £135.00")
    print(f"Rate: 10% Special Deal")
    print(f"Source: Direct Manual")
    print(f"State: confirmed")
    
    print("\n🚀 Processing webhook...")
    
    # Process the webhook
    success = process_webhook_update(real_webhook_data)
    
    if success:
        print("✅ SUCCESS! Webhook processed successfully")
        
        # Verify in database
        from reservations.models import Reservation
        try:
            reservation = Reservation.objects.get(
                reservation_id='5096406',
                room_name='Room Three'
            )
            print(f"\n📊 Database Record:")
            print(f"  Reservation ID: {reservation.reservation_id}")
            print(f"  Guest Name: {reservation.guest_name}")
            print(f"  Room: {reservation.room_name}")
            print(f"  Check-in: {reservation.dtstart.date()}")
            print(f"  Check-out: {reservation.dtend.date()}")
            print(f"  Nights: {reservation.nights}")
            print(f"  Price: £{reservation.price}")
            print(f"  Rate Type: {reservation.rate_type}")
            print(f"  Status: {reservation.status}")
            print(f"  Last Synced: {reservation.last_synced}")
            
        except Reservation.DoesNotExist:
            print("❌ Reservation not found in database")
        except Exception as e:
            print(f"❌ Error checking database: {e}")
            
    else:
        print("❌ FAILED! Webhook processing failed")
    
    print("\n" + "="*60)
    print("Test completed!")

if __name__ == "__main__":
    test_real_webhook_data()
