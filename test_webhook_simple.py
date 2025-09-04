#!/usr/bin/env python3
"""
Simple webhook test to isolate the issue
"""

import requests
import json

def test_simple_webhook():
    """Test webhook with simple data"""
    
    print("🧪 SIMPLE WEBHOOK TEST")
    print("="*50)
    
    # Test 1: Simple JSON
    print("\n1. Testing simple JSON...")
    simple_data = {"test": "data"}
    
    try:
        response = requests.post(
            'http://localhost:8000/reservations/webhook/',
            json=simple_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 2: Your actual webhook data
    print("\n2. Testing your actual webhook data...")
    
    webhook_data = {
        "{\"reservation_id\":5096406,\"reservation_state\":\"confirmed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":null,\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Yuliana\",\"surname\":\"Sigar\",\"full_name\":\"Yuliana Sigar\",\"email\":\"jwheathcote@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
            "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room Three\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-18\",\"nights\":1,\"booking_cost\":135.0,\"rate_type\":\"10% Special Deal\",\"adults\":2,\"total_nights\":1,\"property_name\":\"Room Three\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
        }
    }
    
    try:
        response = requests.post(
            'http://localhost:8000/reservations/webhook/',
            json=webhook_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "="*50)
    print("Test completed!")

if __name__ == "__main__":
    test_simple_webhook()
