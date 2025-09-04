import os
import time
import re
import json
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Any
from requests.exceptions import RequestException
from icalendar import Calendar, Event

def extract_from_summary(summary: str) -> Dict[str, str]:
    """
    From a summary like "R_3994819 - Room Three - Anaïs Pierre-Antoine",
    extract reservation_id, room_name, guest_name.
    """
    parts = [p.strip() for p in summary.split(" - ")]
    return {
        "reservation_id": parts[0] if len(parts) > 0 else None,
        "room_name":      parts[1] if len(parts) > 1 else None,
        "guest_name":     parts[2] if len(parts) > 2 else None,
    }

def extract_from_description(desc: str) -> Dict[str, Any]:
    """
    Parses description text to pull out:
      - number of nights, arrival date → dtstart & dtend
      - email address
      - occupancy
      - rate type
      - price
    """
    data: Dict[str, Any] = {}

    # 1) nights & arrival date
    m = re.search(r"(\d+)\s+nights\s+from\s+(\d{1,2}\s+\w+\s+\d{4})", desc)
    if m:
        nights = int(m.group(1))
        arrival = datetime.strptime(m.group(2), "%d %b %Y")
        data["nights"]  = nights
        data["dtstart"] = arrival.isoformat()
        data["dtend"]   = (arrival + timedelta(days=nights)).isoformat()

    # 2) email
    m = re.search(r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", desc)
    data["email"] = m.group(1) if m else None

    # 3) occupancy
    m = re.search(r"Occupancy:\s*([^\n\r]+)", desc)
    data["occupancy"] = m.group(1).strip() if m else None

    # 4) rate type
    m = re.search(r"Rate\s*Type:\s*([^\n\r]+)", desc)
    data["rate_type"] = m.group(1).strip() if m else None

    # 5) price
    m = re.search(r"Price:\s*([\d\.]+)", desc)
    data["price"] = float(m.group(1)) if m else None

    return data

def parse_events(cal: Calendar) -> List[Dict[str, Any]]:
    """
    Walk through VEVENTs, enrich each with:
      - reservation_id, room_name, guest_name
      - nights, dtstart, dtend, email, occupancy, rate_type, price
    """
    events: List[Dict[str, Any]] = []
    for component in cal.walk():
        if not isinstance(component, Event):
            continue

        raw_summary     = str(component.get('summary')     or "")
        raw_location    = str(component.get('location')    or "")
        raw_description = str(component.get('description') or "")

        summary_data = extract_from_summary(raw_summary)
        desc_data    = extract_from_description(raw_description)

        # Fallback to iCal dtstart/dtend if available
        dtstart_val = component.decoded('dtstart', None)
        dtend_val   = component.decoded('dtend',   None)
        dtstart_iso = dtstart_val.isoformat() if isinstance(dtstart_val, datetime) else desc_data.get("dtstart")
        dtend_iso   = dtend_val.isoformat()   if isinstance(dtend_val,   datetime) else desc_data.get("dtend")

        event = {
            **summary_data,
            **desc_data,
            "dtstart":     dtstart_iso,
            "dtend":       dtend_iso,
            "location":    raw_location or None,
            "description": raw_description or None
        }
        events.append(event)

    return events

def save_events_to_json(events: List[Dict[str, Any]], filename: str) -> None:
    """
    Saves the list of event dicts to a JSON file with pretty formatting.
    """
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(events, f, ensure_ascii=False, indent=2)

def download_ics_file(url: str, filename: str) -> None:
    """
    Downloads the .ics file and writes it to disk, following all redirects.
    """
    resp = requests.get(url, stream=True, timeout=30)
    if resp.status_code == 404:
        raise FileNotFoundError(f"Calendar not found (404): {url}")
    resp.raise_for_status()

    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'wb') as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

def download_with_retries(
    url: str,
    filename: str,
    retries: int = 3,
    backoff: float = 2.0
) -> None:
    """
    Attempts to download the .ics file up to `retries` times,
    with exponential backoff between attempts.
    """
    last_exc: Exception = None  # type: ignore
    for attempt in range(1, retries + 1):
        try:
            download_ics_file(url, filename)
            print(f"Downloaded ICS on attempt {attempt}")
            return
        except (RequestException, FileNotFoundError) as e:
            last_exc = e
            print(f"[Attempt {attempt}/{retries}] failed: {e}")
            if attempt < retries:
                time.sleep(backoff ** attempt)
    raise last_exc

def get_ics_events(
    url: str,
    download_path: str = 'downloads/calendar.ics',
    output_json: str   = 'events.json',
    clean_up: bool     = True
) -> None:
    """
    Orchestrates:
      1. Download ICS (with retries) → download_path
      2. Parse & enrich events
      3. Save to output_json
      4. Clean up the .ics download if requested
    """
    download_with_retries(url, download_path)

    try:
        with open(download_path, 'rb') as f:
            cal = Calendar.from_ical(f.read())
        events = parse_events(cal)
        save_events_to_json(events, output_json)
        print(f"Parsed {len(events)} events → '{output_json}'.")
    finally:
        if clean_up and os.path.exists(download_path):
            os.remove(download_path)
            parent = os.path.dirname(download_path)
            if parent and os.path.isdir(parent) and not os.listdir(parent):
                os.rmdir(parent)

if __name__ == "__main__":
    CALENDAR_URL = (
        "https://theluxuryinn.innstyle.co.uk/rails/active_storage/"
        "blobs/redirect/eyJfcmFpbHMiOnsiZGF0YSI6MjkwLCJwdXIiOiJibG9iX2lkIn19--"
        "36764f1b75dfe1babc0ecfcbb231c143c96961f0/the-luxury-inn.ics"
    )
    get_ics_events(CALENDAR_URL)
