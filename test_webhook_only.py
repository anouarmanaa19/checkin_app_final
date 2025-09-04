#!/usr/bin/env python3
"""
Test script for webhook functionality only
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import process_webhook_update, process_webhook_cancellation

def test_webhook_functionality():
    """Test webhook update and cancellation with existing reservation data"""
    
    print("="*60)
    print("TESTING WEBHOOK FUNCTIONALITY")
    print("="*60)
    
    # Test webhook update with existing reservation ID
    print("\n1. TESTING WEBHOOK UPDATE...")
    
    # Use a reservation ID that exists in your database
    sample_webhook_update = {
        "{\"reservation_id\":\"R_5013615\",\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton Updated\",\"email\":\"sophie.updated@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-19\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success = process_webhook_update(sample_webhook_update)
    if success:
        print("✓ Webhook update test successful")
    else:
        print("✗ Webhook update test failed")
    
    # Test webhook cancellation
    print("\n2. TESTING WEBHOOK CANCELLATION...")
    
    sample_webhook_cancellation = {
        "{\"reservation_id\":\"R_5013615\",\"reservation_state\":\"cancelled\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton\",\"email\":\"sophie@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"cancelled\",\"cancellation_date\":\"2025-08-24T10:00:00.000 01:00\",\"cancellation_reason\":\"Guest request\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-19\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    success = process_webhook_cancellation(sample_webhook_cancellation)
    if success:
        print("✓ Webhook cancellation test successful")
    else:
        print("✗ Webhook cancellation test failed")
    
    print("\n" + "="*60)
    print("WEBHOOK TESTING COMPLETE")
    print("="*60)

if __name__ == "__main__":
    test_webhook_functionality()
