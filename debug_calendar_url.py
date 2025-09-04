#!/usr/bin/env python
"""
Debug script to investigate the calendar URL issue
Test different approaches to access the calendar
"""

import requests
import urllib.parse
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def test_calendar_url():
    """Test different ways to access the calendar URL"""
    
    url = (
        "https://theluxuryinn.innstyle.co.uk/rails/active_storage/"
        "blobs/redirect/eyJfcmFpbHMiOnsiZGF0YSI6MjkwLCJwdXIiOiJibG9iX2lkIn19--"
        "36764f1b75dfe1babc0ecfcbb231c143c96961f0/the-luxury-inn.ics"
    )
    
    print(f"🔍 Testing calendar URL: {url}")
    print(f"🔍 URL length: {len(url)} characters")
    
    # Decode the base64 part to see what's inside
    import base64
    import json
    try:
        encoded_part = "eyJfcmFpbHMiOnsiZGF0YSI6MjkwLCJwdXIiOiJibG9iX2lkIn19"
        decoded = base64.b64decode(encoded_part + "==")  # Add padding
        print(f"🔍 Decoded token: {decoded}")
        parsed = json.loads(decoded)
        print(f"🔍 Parsed JSON: {parsed}")
    except Exception as e:
        print(f"🔍 Token decode error: {e}")
    
    # Test approaches
    approaches = [
        {
            'name': 'Standard Browser',
            'headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
        },
        {
            'name': 'Calendar Client',
            'headers': {
                'User-Agent': 'Mozilla/5.0 (compatible; Google-Calendar-Importer)',
                'Accept': 'text/calendar,*/*',
                'Accept-Language': 'en-US,en;q=0.9',
            }
        },
        {
            'name': 'Minimal',
            'headers': {
                'User-Agent': 'Calendar-Sync/1.0',
                'Accept': '*/*'
            }
        }
    ]
    
    for approach in approaches:
        print(f"\n🧪 Testing: {approach['name']}")
        
        try:
            # Create session with retries
            session = requests.Session()
            # Fix for newer urllib3 versions
            try:
                retry_strategy = Retry(
                    total=3,
                    status_forcelist=[429, 500, 502, 503, 504],
                    allowed_methods=["HEAD", "GET", "OPTIONS"]  # New parameter name
                )
            except TypeError:
                # Fallback for older versions
                retry_strategy = Retry(
                    total=3,
                    status_forcelist=[429, 500, 502, 503, 504],
                    method_whitelist=["HEAD", "GET", "OPTIONS"]  # Old parameter name
                )
            adapter = HTTPAdapter(max_retries=retry_strategy)
            session.mount("http://", adapter)
            session.mount("https://", adapter)
            
            session.headers.update(approach['headers'])
            
            # First try HEAD request to see if URL exists
            print("  🔍 HEAD request...")
            head_response = session.head(url, timeout=10, allow_redirects=True)
            print(f"  📊 HEAD: {head_response.status_code} {head_response.reason}")
            
            # Then try GET
            print("  🔍 GET request...")
            response = session.get(url, timeout=30, allow_redirects=True)
            
            print(f"  📊 Status: {response.status_code} {response.reason}")
            print(f"  📊 Content-Type: {response.headers.get('content-type', 'unknown')}")
            print(f"  📊 Content-Length: {response.headers.get('content-length', 'unknown')}")
            print(f"  📊 Final URL: {response.url}")
            
            if response.status_code == 200:
                content_preview = response.text[:200] if response.text else response.content[:200]
                print(f"  ✅ SUCCESS! Content preview: {content_preview}...")
                return response
            else:
                print(f"  ❌ Failed. Response preview: {response.text[:200]}...")
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
    
    print("\n🔍 All approaches failed!")
    
    # Test if the base URL exists
    base_url = "https://theluxuryinn.innstyle.co.uk/"
    try:
        print(f"\n🔍 Testing base URL: {base_url}")
        response = requests.get(base_url, timeout=10)
        print(f"📊 Base URL status: {response.status_code}")
    except Exception as e:
        print(f"❌ Base URL error: {e}")

if __name__ == "__main__":
    test_calendar_url()