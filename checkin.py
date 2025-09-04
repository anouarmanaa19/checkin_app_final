import datetime
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
import pytz

# Configuration
SERVICE_ACCOUNT_FILE = 'service-account.json'  # Path to your service account key file
CALENDAR_ID = 'elg5ud1pq426tdtmu2e1ngbsmbu4dhj1@import.calendar.google.com'  # Use 'primary' for your main calendar
OUTPUT_FILE = 'calendar_events.json'
TIMEZONE = 'UTC'  # Change to your timezone (e.g., 'America/New_York')
DAYS_TO_FETCH = 30  # Number of days to retrieve events for
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

def get_calendar_service():
    """Authenticate using service account credentials"""
    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return build('calendar', 'v3', credentials=credentials)

def fetch_events():
    """Fetch calendar events and save to JSON"""
    service = get_calendar_service()
    
    # Calculate time range
    tz = pytz.timezone(TIMEZONE)
    now = datetime.datetime.now(tz)
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_date = now + datetime.timedelta(days=DAYS_TO_FETCH)
    
    events_result = service.events().list(
        calendarId=CALENDAR_ID,
        timeMin=start_of_day.isoformat(),
        timeMax=end_date.isoformat(),
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])
    
    # Process events for JSON serialization
    serializable_events = []
    for event in events:
        # Handle different date/time formats
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))
        
        serializable_event = {
            'id': event['id'],
            'summary': event.get('summary', 'No Title'),
            'start': start,
            'end': end,
            'description': event.get('description', ''),
            'location': event.get('location', ''),
            'status': event.get('status', 'confirmed'),
            'organizer': event.get('organizer', {}).get('email', '')
        }
        serializable_events.append(serializable_event)
    
    # Save to JSON file
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(serializable_events, f, indent=2, default=str)
    
    print(f"Saved {len(serializable_events)} events to {OUTPUT_FILE}")

if __name__ == '__main__':
    fetch_events()