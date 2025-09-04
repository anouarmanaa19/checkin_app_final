#!/usr/bin/env python3
"""
Test script for selective booking cancellation in multi-room reservations
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import process_webhook_cancellation
from reservations.models import Reservation

def test_selective_cancellation():
    print("🧪 TESTING SELECTIVE BOOKING CANCELLATION")
    print("="*60)
    
    # First, let's see what reservations exist
    reservations = Reservation.objects.filter(reservation_id__startswith='R_5096406')
    print(f"📋 Current reservations for R_5096406:")
    for res in reservations:
        print(f"   - {res.reservation_id}: {res.room_name} ({res.dtstart.date()} to {res.dtend.date()}) - Status: {res.status}")
    
    if reservations.count() == 0:
        print("❌ No reservations found for testing. Please create some test data first.")
        return
    
    print(f"\n🎯 SCENARIO 1: Cancel specific room with room name")
    print("-" * 50)
    
    # Test cancelling a specific room
    cancellation_webhook = {
        "{\"reservation_id\":5096406,\"reservation_state\":\"cancelled\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Yuliana\",\"surname\":\"Sigar\",\"full_name\":\"Yuliana Sigar\",\"email\":\"jwheathcote@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Three\",\"status\":\"cancelled\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-18\",\"nights\":1,\"booking_cost\":135.0,\"rate_type\":\"10% Special Deal\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Three\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    print("🚀 Processing cancellation webhook...")
    success = process_webhook_cancellation(cancellation_webhook)
    
    if success:
        print("✅ Cancellation processed successfully!")
    else:
        print("❌ Cancellation failed!")
    
    print(f"\n📊 RESULTS: Reservations after cancellation:")
    updated_reservations = Reservation.objects.filter(reservation_id__startswith='R_5096406')
    for res in updated_reservations:
        status_emoji = "✅" if res.status == "ACTIVE" else "❌" if res.status == "CANCELLED" else "⏳"
        print(f"   {status_emoji} {res.reservation_id}: {res.room_name} ({res.dtstart.date()} to {res.dtend.date()}) - Status: {res.status}")
    
    print(f"\n📈 SUMMARY:")
    active_count = updated_reservations.filter(status='ACTIVE').count()
    cancelled_count = updated_reservations.filter(status='CANCELLED').count()
    print(f"   Active bookings: {active_count}")
    print(f"   Cancelled bookings: {cancelled_count}")
    
    if cancelled_count > 0 and active_count > 0:
        print("🎉 SUCCESS: Selective cancellation working! Some bookings cancelled, others remain active.")
    elif cancelled_count > 0 and active_count == 0:
        print("⚠️  All bookings were cancelled (this might be expected if only one booking existed)")
    else:
        print("❓ No changes detected")
    
    print("\n" + "="*60)
    print("Test completed!")

if __name__ == "__main__":
    test_selective_cancellation()
