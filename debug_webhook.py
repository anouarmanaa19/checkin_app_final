#!/usr/bin/env python3
"""
Debug script to examine webhook data structure
"""

import os
import sys
import django
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

def debug_webhook_structure():
    """Debug the webhook data structure"""
    
    print("="*60)
    print("DEBUGGING WEBHOOK DATA STRUCTURE")
    print("="*60)
    
    # Sample webhook data
    sample_webhook = {
        "{\"reservation_id\":\"R_5013615\",\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton Updated\",\"email\":\"sophie.updated@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-19\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    print("Webhook data structure:")
    print(f"Type: {type(sample_webhook)}")
    print(f"Keys: {list(sample_webhook.keys())}")
    print(f"Number of keys: {len(sample_webhook)}")
    
    print("\nExamining each key:")
    for i, (key, value) in enumerate(sample_webhook.items()):
        print(f"\nKey {i+1}:")
        print(f"  Type: {type(key)}")
        print(f"  Length: {len(str(key))}")
        print(f"  Content: {key[:100]}...")
        print(f"  Contains 'reservation_id': {'reservation_id' in key}")
        print(f"  Contains 'reservation_state': {'reservation_state' in key}")
        print(f"  Contains 'booking_id': {'booking_id' in key}")
        
        # Try to parse the key as JSON
        try:
            parsed = json.loads(key)
            print(f"  JSON parse success: Yes")
            print(f"  Parsed keys: {list(parsed.keys())}")
        except json.JSONDecodeError as e:
            print(f"  JSON parse success: No - {e}")
    
    print("\nExamining values:")
    for i, (key, value) in enumerate(sample_webhook.items()):
        print(f"\nValue {i+1}:")
        print(f"  Type: {type(value)}")
        print(f"  Content: {value}")
        
        if isinstance(value, dict):
            for sub_key, sub_value in value.items():
                print(f"    Sub-key: {sub_key[:50]}...")
                print(f"    Sub-value: {sub_value}")
                
                # Try to parse sub-key as JSON
                try:
                    parsed = json.loads(sub_key)
                    print(f"    Sub-key JSON parse: Yes - {list(parsed.keys())}")
                except json.JSONDecodeError as e:
                    print(f"    Sub-key JSON parse: No - {e}")

if __name__ == "__main__":
    debug_webhook_structure()
