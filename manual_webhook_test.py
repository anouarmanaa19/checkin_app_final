#!/usr/bin/env python3
"""
Manual Webhook Testing Script

This script allows you to manually test the webhook endpoint
with different reservation states and data.
"""

import requests
import json
import time

# Configuration
WEBHOOK_URL = "http://localhost:8000/reservations/webhook/"
TEST_RESERVATION_ID = "9999999"

def create_webhook_data(reservation_state, guest_name="Manual Tester", room_name="Test Suite", 
                       arriving="2025-12-25", leaving="2025-12-27", price=200.0):
    """Create webhook data for testing"""
    
    return {
        f'{{"reservation_id":"{TEST_RESERVATION_ID}","reservation_state":"{reservation_state}","source":"Manual Test","currency":"gbp","made_by":"test@example.com","reservation_created_on":"{time.strftime("%Y-%m-%dT%H:%M:%S.000 01:00")}","property_name":"Test Hotel","property_subdomain":"testhotel","private_notes":"Manual test - {reservation_state}","cost_of_bookings":{price},"total_before_payments":{price},"total_payments":0.0,"total_refunds":0.0,"total_outstanding":{price},"booker":{{"booker_id":9999999,"first_name":"Manual","surname":"Tester","full_name":"{guest_name}","email":"manual@test.com","phone":"07123456789","address_line_1":"123 Test Street","address_line_2":"Test City","town":"London","county":"London","postcode":"SW1A 1AA","country":"United Kingdom"}},"bookings":": {
            f'{{"booking_id":9999999,"date_of_booking":"{time.strftime("%Y-%m-%dT%H:%M:%S.000 01:00")}","staying_in":"{room_name}","status":"confirmed","cancellation_date":null,"cancellation_reason":"unknown","arriving":"{arriving}","leaving":"{leaving}","nights":2,"booking_cost":{price},"rate_type":"Test Rate","adults":2,"total_nights":2,"property_name":"{room_name}","property_id":99999,"property_ref":"unknown","checked_in":null,"checked_out":null,"guests":""}}": ""
        }
    }

def test_webhook(reservation_state, description, **kwargs):
    """Test a specific webhook state"""
    print(f"\n{'='*60}")
    print(f"TESTING: {description}")
    print(f"State: {reservation_state}")
    print(f"{'='*60}")
    
    # Create webhook data
    webhook_data = create_webhook_data(reservation_state, **kwargs)
    
    try:
        # Send POST request
        response = requests.post(
            WEBHOOK_URL,
            json=webhook_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ SUCCESS!")
        else:
            print("❌ FAILED!")
            
    except requests.exceptions.ConnectionError:
        print("❌ CONNECTION ERROR: Make sure Django server is running on localhost:8000")
    except Exception as e:
        print(f"❌ ERROR: {e}")

def interactive_test():
    """Interactive testing menu"""
    print("🧪 MANUAL WEBHOOK TESTING")
    print("="*50)
    
    while True:
        print("\nChoose a test:")
        print("1. New Reservation (confirmed)")
        print("2. Reservation Update (date changed)")
        print("3. Reservation Cancellation (cancelled)")
        print("4. Custom Test")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            test_webhook("confirmed", "New Reservation Created")
            
        elif choice == "2":
            test_webhook("date changed", "Reservation Updated", 
                        guest_name="Manual Tester Updated",
                        arriving="2025-12-26", leaving="2025-12-28")
            
        elif choice == "3":
            test_webhook("cancelled", "Reservation Cancelled")
            
        elif choice == "4":
            print("\nCustom Test Options:")
            guest_name = input("Guest name (default: Manual Tester): ").strip() or "Manual Tester"
            room_name = input("Room name (default: Test Suite): ").strip() or "Test Suite"
            arriving = input("Arrival date YYYY-MM-DD (default: 2025-12-25): ").strip() or "2025-12-25"
            leaving = input("Departure date YYYY-MM-DD (default: 2025-12-27): ").strip() or "2025-12-27"
            price = input("Price (default: 200.0): ").strip() or "200.0"
            
            try:
                price = float(price)
                test_webhook("confirmed", "Custom Test", 
                            guest_name=guest_name, room_name=room_name,
                            arriving=arriving, leaving=leaving, price=price)
            except ValueError:
                print("❌ Invalid price. Using default 200.0")
                test_webhook("confirmed", "Custom Test", 
                            guest_name=guest_name, room_name=room_name,
                            arriving=arriving, leaving=leaving)
            
        elif choice == "5":
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please enter 1-5.")

def quick_test():
    """Run all tests quickly"""
    print("🚀 QUICK TEST - All Webhook States")
    print("="*50)
    
    # Test 1: New reservation
    test_webhook("confirmed", "New Reservation Created")
    time.sleep(1)
    
    # Test 2: Update reservation
    test_webhook("date changed", "Reservation Updated", 
                guest_name="Manual Tester Updated",
                arriving="2025-12-26", leaving="2025-12-28")
    time.sleep(1)
    
    # Test 3: Cancel reservation
    test_webhook("cancelled", "Reservation Cancelled")
    
    print("\n🎯 Quick test completed!")

if __name__ == "__main__":
    print("Webhook Testing Options:")
    print("1. Interactive testing (choose tests one by one)")
    print("2. Quick test (run all tests automatically)")
    
    choice = input("\nChoose option (1 or 2): ").strip()
    
    if choice == "2":
        quick_test()
    else:
        interactive_test()
