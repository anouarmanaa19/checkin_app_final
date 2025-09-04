#!/usr/bin/env python3
"""
Debug script to see what data is being extracted from webhook
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.services.calendar_processor import CalendarDataProcessor

def debug_webhook_extraction():
    """Debug the webhook data extraction"""
    
    print("="*60)
    print("DEBUGGING WEBHOOK DATA EXTRACTION")
    print("="*60)
    
    processor = CalendarDataProcessor()
    
    # Sample webhook data
    sample_webhook = {
        "{\"reservation_id\":\"R_5013615\",\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton Updated\",\"email\":\"sophie.updated@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-19\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    print("Testing webhook data extraction...")
    
    # Call the private method directly for debugging
    extracted_data = processor._extract_webhook_data(sample_webhook)
    
    if extracted_data:
        print("✓ Data extraction successful!")
        print(f"Extracted data:")
        for key, value in extracted_data.items():
            print(f"  {key}: {value}")
    else:
        print("✗ Data extraction failed")

if __name__ == "__main__":
    debug_webhook_extraction()
