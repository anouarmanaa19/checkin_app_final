#!/usr/bin/env python
"""
Demo script to show summer/non-summer time window switching functionality
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_checkin.settings')
django.setup()

from reservations.models import TimeWindowSettings
from reservations.utils import calculate_optimal_code_time, get_code_window_info
from datetime import datetime
from django.utils import timezone

def demo_time_window_switching():
    print("🌞🌙 Summer/Non-Summer Time Window Switching Demo")
    print("=" * 60)
    
    # Get or create settings
    summer_settings = TimeWindowSettings.get_default_summer_settings()
    non_summer_settings = TimeWindowSettings.get_default_non_summer_settings()
    
    # Configure non-summer settings (1 hour earlier than summer)
    non_summer_settings.window_1_start = 0   # 12:00 AM (was 1:00 AM)
    non_summer_settings.window_2_start = 4   # 4:00 AM (was 5:00 AM)
    non_summer_settings.window_3_start = 8   # 8:00 AM (was 9:00 AM)
    non_summer_settings.window_4_start = 12  # 12:00 PM (was 1:00 PM)
    non_summer_settings.window_5_start = 16  # 4:00 PM (was 5:00 PM)
    non_summer_settings.window_6_start = 20  # 8:00 PM (was 9:00 PM)
    non_summer_settings.save()
    
    print(f"📅 Summer Settings: {summer_settings.get_window_starts()}")
    print(f"❄️  Non-Summer Settings: {non_summer_settings.get_window_starts()}")
    print()
    
    # Test times
    test_times = [
        ("2:30 PM", datetime(2024, 1, 15, 14, 30)),
        ("4:45 PM", datetime(2024, 1, 15, 16, 45)),
        ("10:15 PM", datetime(2024, 1, 15, 22, 15)),
    ]
    
    for time_name, test_time in test_times:
        test_time = timezone.make_aware(test_time)
        
        print(f"🕐 Testing arrival time: {time_name}")
        print("-" * 40)
        
        # Test with summer settings
        summer_settings.activate()
        summer_optimal = calculate_optimal_code_time(test_time)
        summer_window = get_code_window_info(test_time)
        
        # Test with non-summer settings
        non_summer_settings.activate()
        non_summer_optimal = calculate_optimal_code_time(test_time)
        non_summer_window = get_code_window_info(test_time)
        
        print(f"🌞 Summer:   {summer_optimal.strftime('%I:%M %p')} - {summer_window['description']}")
        print(f"❄️  Winter:   {non_summer_optimal.strftime('%I:%M %p')} - {non_summer_window['description']}")
        print()
    
    # Show the difference
    print("💡 Key Benefits:")
    print("   • Easy switching between summer and winter time windows")
    print("   • Automatic code generation uses the correct time windows")
    print("   • Check-in form shows appropriate time options")
    print("   • Admin can manage settings through the web interface")
    print()
    
    # Reset to summer
    summer_settings.activate()
    print("✅ Reset to summer settings for normal operation")

if __name__ == "__main__":
    demo_time_window_switching()

