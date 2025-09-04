# Calendar Synchronization System

## Overview
This system automatically synchronizes your calendar data with the database, handling all the edge cases your client requested:
- Guest cancellations (calendar events removed)
- Date changes (calendar events modified)
- Automatic cleanup of data older than 1 month

## Files Created

### Core Components
- `reservations/services/calendar_processor.py` - Main sync logic
- `reservations/management/commands/sync_calendar.py` - Django management command
- `reservations/management/commands/run_full_calendar_sync.py` - Full extraction + sync command

### Database Changes
- Added calendar sync fields to `Reservation` model:
  - `calendar_event_id` - Links to calendar events
  - `status` - ACTIVE/CANCELLED/COMPLETED
  - `last_synced` - Timestamp of last sync
  - `cancelled_at` - When cancellation happened

### UI Enhancements
- Added "Sync Calendar" button to dashboard
- Added Rate Type column to reservations list
- Shows sync status and cancelled reservations
- Added rate_type field to edit reservation form

## Usage

### 1. Manual Sync via Dashboard
Click the "Sync Calendar" button on the dashboard to sync existing `events.json` with database.

### 2. Command Line Options

#### Sync only (using existing events.json):
```bash
python manage.py sync_calendar
```

#### Sync with custom file:
```bash
python manage.py sync_calendar --file my_events.json
```

#### Full sync (extraction + database sync):
```bash
python manage.py run_full_calendar_sync
```

### 3. Standalone Scripts

#### Sync only:
```bash
python sync_calendar.py
```

#### Full extraction + sync:
```bash
python sync_and_extract.py
```

## How It Handles Client Requirements

### ✅ Guest Cancels Booking
- When calendar event is removed from ICS feed
- Reservation status changes to 'CANCELLED'
- Data is preserved for historical records
- Shows red "Cancelled" badge in reservations list

### ✅ Guest Changes Dates  
- Detects date changes in calendar events
- Updates `dtstart/dtend` in database
- Adjusts related check-in times if needed
- Logs all changes for audit trail

### ✅ Automatic Cleanup
- Removes reservations/check-ins older than 30 days
- Only removes COMPLETED/CANCELLED reservations
- ACTIVE reservations preserved regardless of age
- Runs automatically during each sync

## Data Flow

```
Your calendar_fetch.py → events.json → Calendar Processor → Database
                                    ↓
                            Handles: Create/Update/Cancel/Cleanup
```

## Expected Data Format

Your `events.json` should contain:
```json
[
  {
    "reservation_id": "R_12345",
    "guest_name": "John Smith", 
    "room_name": "Room One",
    "dtstart": "2025-08-10T00:00:00",
    "dtend": "2025-08-12T00:00:00",
    "email": "john@example.com",
    "rate_type": "Bed & Breakfast",
    "price": 150.00,
    "occupancy": "2 Adults",
    "nights": 2,
    "description": "Additional details..."
  }
]
```

## Scheduling

### Automatic Sync (Recommended)
Set up a cron job to run sync automatically:

```bash
# Every hour
0 * * * * cd /path/to/project && python manage.py sync_calendar

# Full sync daily at 2 AM  
0 2 * * * cd /path/to/project && python sync_and_extract.py
```

### Windows Task Scheduler
Create a scheduled task to run `sync_and_extract.py` daily.

## Monitoring

Check the admin interface or run this command to see sync status:
```bash
python manage.py shell -c "
from reservations.models import Reservation
print(f'Total: {Reservation.objects.count()}')
print(f'Active: {Reservation.objects.filter(status=\"ACTIVE\").count()}')
print(f'Cancelled: {Reservation.objects.filter(status=\"CANCELLED\").count()}')
print(f'Last sync: {Reservation.objects.order_by(\"-last_synced\").first().last_synced}')
"
```

## Troubleshooting

### No events.json file
Make sure your `calendar_fetch.py` script creates an `events.json` file in the project root.

### Sync errors
Check Django logs or run with `--verbosity 2` for detailed output:
```bash
python manage.py sync_calendar --verbosity 2
```

### Database issues
Reset sync status if needed:
```bash
python manage.py shell -c "
from reservations.models import Reservation
Reservation.objects.update(calendar_event_id=None, status='ACTIVE')
"
```

Your calendar synchronization system is now fully implemented and ready to handle all the scenarios your client requested!