import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime, timedelta
import re
import time
from django.conf import settings


# ─── CONFIG ────────────────────────────────────────────────────────────────────
BASE_URL       = "https://enterprise.masterlockvault.eu"
LOGIN_PAGE     = f"{BASE_URL}/theluxuryinn/Account/Login/"
GENERATE_PAGE  = f"{BASE_URL}/Scripts/app/devices/tac/generateDeviceTac.html?v=1"
API_URL        = f"{BASE_URL}/api/deviceTac"

USERNAME       = getattr(settings, 'MASTERLOCK_USER', None)
PASSWORD       = getattr(settings, 'MASTERLOCK_PASS', None)

# Session cache to avoid logging in every time
SESSION_CACHE = {
    'session': None,
    'created_at': None,
    'last_used': None
}

# Session validity: 30 minutes (adjust based on actual session timeout)
SESSION_VALIDITY_MINUTES = 30

def is_session_valid():
    """Check if the cached session is still valid"""
    if not SESSION_CACHE['session'] or not SESSION_CACHE['created_at']:
        return False
    
    # Check if session is older than validity period
    age_minutes = (time.time() - SESSION_CACHE['created_at']) / 60
    return age_minutes < SESSION_VALIDITY_MINUTES

def get_cached_session():
    """Get a valid cached session or create a new one"""
    if is_session_valid():
        print(f"✅ Using cached session (age: {int((time.time() - SESSION_CACHE['created_at']) / 60)} minutes)")
        SESSION_CACHE['last_used'] = time.time()
        return SESSION_CACHE['session']
    else:
        print("🔄 Session expired or not available, logging in...")
        session = login_and_get_session()
        SESSION_CACHE['session'] = session
        SESSION_CACHE['created_at'] = time.time()
        SESSION_CACHE['last_used'] = time.time()
        return session

def test_session_validity(session):
    """Test if a session is still valid by making a simple request"""
    try:
        # Try to access a protected page
        test_url = f"{BASE_URL}/theluxuryinn/"
        resp = session.get(test_url, timeout=5)
        
        # If we get redirected to login, session is invalid
        if "/Login/" in resp.url or "login" in resp.url.lower():
            print("❌ Session test failed - redirected to login")
            return False
        
        print("✅ Session test passed - still valid")
        return True
    except Exception as e:
        print(f"❌ Session test failed: {e}")
        return False

def clear_session_cache():
    """Clear the session cache to force a new login"""
    global SESSION_CACHE
    SESSION_CACHE['session'] = None
    SESSION_CACHE['created_at'] = None
    SESSION_CACHE['last_used'] = None
    print("🗑️ Session cache cleared")

def get_session_info():
    """Get information about the current session cache"""
    if not SESSION_CACHE['session']:
        return "No cached session"
    
    age_minutes = int((time.time() - SESSION_CACHE['created_at']) / 60) if SESSION_CACHE['created_at'] else 0
    last_used_minutes = int((time.time() - SESSION_CACHE['last_used']) / 60) if SESSION_CACHE['last_used'] else 0
    
    return {
        'has_session': True,
        'age_minutes': age_minutes,
        'last_used_minutes': last_used_minutes,
        'is_valid': is_session_valid()
    }

# ─── 1) LOGIN ───────────────────────────────────────────────────────────────────
def login_and_get_session():
    session = requests.Session()
    # Use mobile browser User-Agent that works
    session.headers["User-Agent"] = (
        "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/138.0.0.0 Mobile Safari/537.36 Edg/138.0.0.0"
    )

    # Get login page with timeout
    r = session.get(LOGIN_PAGE, timeout=10)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    form = soup.select_one("form#signin")
    if not form:
        raise RuntimeError("Login form not found")

    # Prepare login payload
    login_action = urljoin(LOGIN_PAGE, form["action"])
    payload = {inp["name"]: inp.get("value", "")
               for inp in form.select("input[type=hidden]")}
    payload.update(Email=USERNAME, Password=PASSWORD)

    # Login headers
    login_headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept":       "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Origin":       BASE_URL,
        "Referer":      LOGIN_PAGE,
        "X-XSRF-TOKEN": payload["__RequestVerificationToken"],
    }
    
    # Submit login
    resp = session.post(login_action, data=payload, headers=login_headers)
    resp.raise_for_status()
    if "/Login/" in resp.url:
        raise RuntimeError("Login failed")
    
    print("✅ Logged in successfully")
    return session

# ─── 2) GET XSRF TOKEN ──────────────────────────────────────────────────────────
def get_xsrf_token(session):
    """Get the long XSRF token from the main application page"""
    main_app_url = f"{BASE_URL}/theluxuryinn/"
    
    resp = session.get(main_app_url, headers={
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "fr,fr-FR;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Sec-Ch-Ua": '"Not)A;Brand";v="8", "Chromium";v="138", "Microsoft Edge";v="138"',
        "Sec-Ch-Ua-Mobile": "?1",
        "Sec-Ch-Ua-Platform": '"Android"',
        "User-Agent": session.headers["User-Agent"],
    }, timeout=10)
    
    soup = BeautifulSoup(resp.text, "html.parser")
    token_input = soup.find("input", {"name": "__RequestVerificationToken"})
    
    if token_input and token_input.get("value"):
        token = token_input["value"]
        print(f"✅ Got XSRF token ({len(token)} chars)")
        return token
    else:
        raise RuntimeError("XSRF token not found")

# ─── 3) GENERATE TEMPORARY CODE ─────────────────────────────────────────────────
def generate_temporary_code(session, device_identifier, lock_id, requested_access_time):
    """Generate temporary access code for specified device and time"""
    
    # Get fresh XSRF token
    xsrf_token = get_xsrf_token(session)
    
    # Prepare request body
    body = {
        "deviceIdentifier": device_identifier,
        "lockId": lock_id,
        "requestedAccessTime": requested_access_time,
        "localOffset": 60,
        "slot": 1
    }
    
    # Headers that match working browser request
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Accept-Language": "fr,fr-FR;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        "Connection": "keep-alive",
        "Content-Type": "application/json;charset=UTF-8",
        "Host": "enterprise.masterlockvault.eu",
        "Origin": "https://enterprise.masterlockvault.eu",
        "Referer": "https://enterprise.masterlockvault.eu/theluxuryinn/",
        "Sec-Ch-Ua": '"Not)A;Brand";v="8", "Chromium";v="138", "Microsoft Edge";v="138"',
        "Sec-Ch-Ua-Mobile": "?1",
        "Sec-Ch-Ua-Platform": '"Android"',
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "X-Xsrf-Token": xsrf_token
    }
    
    # Make API call
    print(f"🔐 Generating code for device {device_identifier}, lock {lock_id}")
    resp = session.post(API_URL, json=body, headers=headers, timeout=10)
    
    if resp.status_code == 200:
        result = resp.json()
        print("✅ Success! Temporary code generated:")
        print(f"   📱 Passcode: {result['passcode']}")
        print(f"   ⏰ Valid from: {result['validOn']}")
        print(f"   ⏰ Valid until: {result['expiresOn']}")
        return result
    else:
        raise RuntimeError(f"API call failed: {resp.status_code} - {resp.text}")

# ─── 4) CONVENIENCE FUNCTION ────────────────────────────────────────────────────
def generate_code_for_time_offset(device_identifier, lock_id, hours_from_now=24):
    """Generate code for a specific time offset from now"""
    future_time = (datetime.utcnow() + timedelta(hours=hours_from_now)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return generate_code(device_identifier, lock_id, future_time)

def generate_code(device_identifier, lock_id, requested_access_time, max_retries=2):
    """Main function to generate temporary access code with session caching"""
    
    # Validate time format
    if not validate_time_format(requested_access_time):
        raise ValueError(f"Invalid time format. Use ISO format: YYYY-MM-DDTHH:MM:SS.000Z\nGot: {requested_access_time}")
    
    # Validate time is in the future
    if not is_future_time(requested_access_time):
        raise ValueError(f"Time must be in the future. Got: {requested_access_time}")
    
    last_exception = None
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"🔄 Attempt {attempt}/{max_retries} to generate temporary code...")
            
            # Get cached session (will login if needed)
            session = get_cached_session()
            
            # Test session validity before using it
            if not test_session_validity(session):
                print("🔄 Session invalid, clearing cache and logging in again...")
                # Clear the cache and force a new login
                SESSION_CACHE['session'] = None
                SESSION_CACHE['created_at'] = None
                session = get_cached_session()
            
            return generate_temporary_code(session, device_identifier, lock_id, requested_access_time)
        except Exception as e:
            last_exception = e
            print(f"❌ Attempt {attempt} failed: {e}")
            
            # If it's a session-related error, clear the cache
            if "login" in str(e).lower() or "unauthorized" in str(e).lower():
                print("🔄 Clearing session cache due to authentication error...")
                SESSION_CACHE['session'] = None
                SESSION_CACHE['created_at'] = None
            
            if attempt < max_retries:
                wait_time = 2 ** attempt  # Exponential backoff: 2, 4 seconds
                print(f"⏳ Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
    
    # If all retries failed, raise the last exception
    raise last_exception

def validate_time_format(time_str):
    """Validate that time string is in correct ISO format"""
    try:
        datetime.strptime(time_str, "%Y-%m-%dT%H:%M:%S.000Z")
        return True
    except ValueError:
        return False

def is_future_time(time_str):
    """Check if the provided time is in the future"""
    try:
        provided_time = datetime.strptime(time_str, "%Y-%m-%dT%H:%M:%S.000Z")
        current_time = datetime.utcnow()
        return provided_time > current_time
    except ValueError:
        return False

# ─── 5) HELPER FUNCTIONS ────────────────────────────────────────────────────────
def create_time_string(year, month, day, hour, minute=0):
    """Helper to create properly formatted time string"""
    return f"{year:04d}-{month:02d}-{day:02d}T{hour:02d}:{minute:02d}:00.000Z"

def generate_code_for_date(device_identifier, lock_id, year, month, day, hour, minute=0):
    """Generate code for a specific date and time"""
    time_str = create_time_string(year, month, day, hour, minute)
    return generate_code(device_identifier, lock_id, time_str)

# ─── MAIN ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Example usage with your parameters
    device_id = "A2GFPN"
    lock_id = 4505
    
    # Method 2: Generate code for exact time using ISO string
    print("\n⏰ Generating code for exact time...")
    exact_time = "2025-08-05T21:00:00.000Z"  # Must be in UTC and future
    try:
        result2 = generate_code(device_id, lock_id, exact_time)
    except ValueError as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure time is in format: YYYY-MM-DDTHH:MM:SS.000Z and in the future")
    
