#!/usr/bin/env python3
"""
Test script for hybrid calendar sync + webhook approach

This demonstrates how to:
1. First sync data from calendar (initial data)
2. Then use webhooks for updates and cancellations
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import (
    CalendarDataProcessor, 
    process_webhook_update, 
    process_webhook_cancellation
)

def test_hybrid_approach():
    """Test the hybrid calendar sync + webhook approach"""
    
    print("="*60)
    print("TESTING HYBRID CALENDAR SYNC + WEBHOOK APPROACH")
    print("="*60)
    
    # Step 1: Initial calendar sync (get base data)
    print("\n1. RUNNING INITIAL CALENDAR SYNC...")
    processor = CalendarDataProcessor()
    
    if os.path.exists('events.json'):
        processor.process_events_json('events.json')
        print("✓ Calendar sync completed")
    else:
        print("⚠ No events.json found - skipping calendar sync")
    
    # Test webhook update
    print("\n2. TESTING WEBHOOK UPDATE...")
    sample_webhook_update = {
        "{\"reservation_id\":\"5013615\",\"reservation_state\":\"date changed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":\"Date modified\",\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton Updated\",\"email\":\"sophie.updated@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-20\",\"leaving\":\"2025-12-22\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success = process_webhook_update(sample_webhook_update)
    if success:
        print("✓ Webhook update test successful")
    else:
        print("✗ Webhook update test failed")
    
    # Test webhook cancellation
    print("\n3. TESTING WEBHOOK CANCELLATION...")
    sample_webhook_cancellation = {
        "{\"reservation_id\":\"5013615\",\"reservation_state\":\"cancelled\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":\"Guest cancelled\",\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton\",\"email\":\"sophie@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"cancelled\",\"cancellation_date\":\"2025-08-24T10:00:00.000 01:00\",\"cancellation_reason\":\"Guest request\",\"arriving\":\"2025-12-20\",\"leaving\":\"2025-12-22\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success = process_webhook_cancellation(sample_webhook_cancellation)
    if success:
        print("✓ Webhook cancellation test successful")
    else:
        print("✗ Webhook cancellation test failed")
    
    # Step 4: Show final summary
    print("\n4. FINAL SUMMARY...")
    print(f"Calendar sync stats: {processor.stats}")
    
    print("\n" + "="*60)
    print("HYBRID APPROACH READY!")
    print("="*60)
    print("✓ Calendar sync for initial data")
    print("✓ Webhook updates for reservation changes")
    print("✓ Webhook cancellations for booking cancellations")
    print("✓ Webhook endpoint: /reservations/webhook/")
    print("\nNext steps:")
    print("1. Configure Make.com to send webhooks to your webhook endpoint")
    print("2. Set up webhook triggers for reservation updates/cancellations")
    print("3. Test with real webhook data from Make.com")

if __name__ == "__main__":
    test_hybrid_approach()
