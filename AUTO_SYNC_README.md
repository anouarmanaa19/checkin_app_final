# Automatic Calendar Sync

This Django project now includes an automatic calendar synchronization system that runs in the background while Django is active. The system will periodically sync your calendar data without requiring external cron jobs or Windows task scheduler.

## Features

✅ **Automatic Background Sync** - Runs while Django is active  
✅ **Configurable Intervals** - From 5 minutes to daily  
✅ **Admin Interface** - Easy management through Django admin  
✅ **Command Line Interface** - Full control via management commands  
✅ **Statistics & Monitoring** - Track sync performance and errors  
✅ **Force Sync** - Trigger immediate sync when needed  
✅ **Auto-Start** - Starts automatically when Django starts (if enabled)  

## Quick Start

### 1. Enable Auto Sync
```bash
python manage.py auto_sync enable
python manage.py auto_sync configure --interval 60  # Sync every hour
python manage.py auto_sync start
```

### 2. Check Status
```bash
python manage.py auto_sync status
```

### 3. Force Immediate Sync
```bash
python manage.py auto_sync force
```

## Management Commands

| Command | Description |
|---------|-------------|
| `python manage.py auto_sync enable` | Enable automatic sync |
| `python manage.py auto_sync disable` | Disable automatic sync |
| `python manage.py auto_sync start` | Start the sync service |
| `python manage.py auto_sync stop` | Stop the sync service |
| `python manage.py auto_sync status` | View detailed status |
| `python manage.py auto_sync configure --interval 60` | Set sync interval |
| `python manage.py auto_sync force` | Force immediate sync |

## Available Sync Intervals

- **5 minutes** - For development/testing
- **15 minutes** - Frequent updates
- **30 minutes** - Regular updates
- **1 hour** - Balanced (recommended)
- **2 hours** - Less frequent
- **6 hours** - Periodic updates
- **12 hours** - Twice daily
- **24 hours** - Daily sync

## Admin Interface

Access the admin interface at `/admin/reservations/syncsettings/` to:

- Enable/disable auto sync
- Change sync intervals
- View sync statistics
- Start/stop the service
- Force immediate sync
- Monitor error information

## Web Interface

Visit `/sync-status/` (while logged in) to view:

- Real-time service status
- Sync statistics
- Error information
- Quick force sync button

## How It Works

1. **Automatic Startup**: When Django starts, the system checks if auto sync is enabled
2. **Background Threading**: Uses Python's `threading.Timer` to schedule sync operations
3. **Database Sync**: Each sync downloads the calendar and updates the database using the existing `DirectCalendarSyncService`
4. **Statistics Tracking**: All sync attempts, successes, and failures are recorded
5. **Error Handling**: Failed syncs are logged and tracked for monitoring

## Logging

Sync operations are logged to:
- **Console**: Real-time status messages
- **File**: Detailed logs in `auto_sync.log`

## Important Notes

- ⚠️ **No External Dependencies**: Does not use cron, Windows Task Scheduler, or external services
- ⚠️ **Django Process Lifecycle**: Sync only runs while Django is active
- ⚠️ **Single Instance**: Only one sync can run at a time per Django instance
- ⚠️ **Safe by Design**: Includes safety checks to prevent data loss
- ⚠️ **Unicode Support**: Some emojis may not display correctly in Windows console (functionality unaffected)

## Monitoring & Troubleshooting

### Check if Auto Sync is Running
```bash
python manage.py auto_sync status
```

### View Logs
```bash
# View recent log entries
tail -f auto_sync.log
```

### Common Issues

1. **Service Not Starting**: Check if auto sync is enabled and interval is set
2. **Sync Failures**: Check calendar URL configuration in Django settings
3. **Unicode Errors in Console**: These are display issues only and don't affect functionality

### Reset Auto Sync
```bash
python manage.py auto_sync disable
python manage.py auto_sync enable
python manage.py auto_sync configure --interval 60
python manage.py auto_sync start
```

## Production Recommendations

- Use **60 minutes** or higher intervals for production
- Monitor sync statistics regularly through admin interface
- Set up log rotation for `auto_sync.log`
- Consider using a process manager (like systemd, supervisor) to ensure Django stays running

## Development/Testing

- Use **5 or 15 minute** intervals for testing
- Force sync with `python manage.py auto_sync force` for immediate testing
- Check `/sync-status/` page for real-time updates (refreshes every 30 seconds)

---

The automatic sync system provides a robust, Django-native solution for keeping your calendar data synchronized without external dependencies.

