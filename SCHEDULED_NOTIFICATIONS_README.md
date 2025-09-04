# Scheduled Guest Notifications System

## Overview

The system now schedules guest check-in notifications to be sent exactly **48 hours before the guest's chosen arrival date**, instead of sending them immediately upon check-in completion.

**🚀 NEW: Auto-Start Feature** - The notification processing service now starts automatically when Django server starts. No separate cron job setup required!

## Key Features

- **Guest Self Check-ins**: Notifications are scheduled for 48 hours before arrival
- **Admin Check-ins**: Notifications are sent immediately (preserves existing behavior)
- **Multiple Notification Types**: Email and WhatsApp/SMS are both scheduled
- **Automatic Fallback**: If arrival is within 48 hours, notifications are sent immediately
- **Admin Dashboard**: Monitor and manage scheduled notifications
- **Retry Mechanism**: Failed notifications can be retried from the admin interface
- **🆕 Admin Missing Check-in Alerts**: Automatically alerts admin when guests haven't checked in 24 hours before arrival

## How It Works

### Guest Check-in Flow
1. Guest completes self check-in form
2. System calculates arrival time from selected check-in date/time
3. System schedules notifications for exactly 48 hours before arrival
4. Notifications include both email and WhatsApp/SMS
5. Guest sees confirmation that notifications will be sent on specific date/time

### Admin Check-in Flow
- **Unchanged**: Admin check-ins continue to send notifications immediately
- This preserves the existing workflow for manual/urgent check-ins

### Processing Scheduled Notifications
- Background process checks for ready notifications every 20 minutes
- Sends notifications when scheduled time is reached
- Tracks delivery status and retry attempts
- Admin can monitor status via dashboard

### Admin Missing Check-in Alerts
- **Automatic Detection**: Every 20 minutes, system checks for reservations starting in 24 hours
- **Alert Criteria**: Guest has not completed check-in AND arrival is within 24 hours
- **Notification Method**: Email sent to Django admins (configured in settings.ADMINS)
- **Prevention**: No duplicate alerts - only one alert per reservation
- **Content**: Includes guest details, reservation info, and direct link to manual check-in

## Setup Instructions

### 1. Database Migration
```bash
python manage.py migrate
```

### 2. Start Django Server
The notification service will start automatically when you run Django:

```bash
# Development
python manage.py runserver

# Production (any WSGI/ASGI server)
gunicorn hotel_checkin.wsgi:application
# or
uwsgi --ini uwsgi.ini
```

**That's it!** The service runs in a background thread and processes notifications every 20 minutes automatically.

### 3. Manual Processing (Optional)
For testing or immediate processing:
```bash
python manage.py process_scheduled_notifications --verbose
```

### 4. Service Management
Monitor and control the service via the admin dashboard:
- **View Status**: Check if service is running
- **Restart Service**: Restart the background thread if needed
- **Process Now**: Manually trigger notification processing

## Admin Dashboard

Access the scheduled notifications dashboard at:
`/dashboard/scheduled-notifications/`

### Dashboard Features
- **Summary Cards**: View counts of pending, sent, failed, and cancelled notifications
- **Process Now**: Manually trigger processing of ready notifications
- **Notification List**: See all scheduled notifications with status and timing
- **Cancel/Retry**: Cancel pending notifications or retry failed ones
- **Error Details**: View detailed error messages for failed notifications

## Notification Types

### Email Notifications
- Uses existing email templates and access code generation
- Includes detailed check-in instructions
- Sent using Django's email system

### WhatsApp/SMS Notifications
- Primary: WhatsApp template message
- Fallback: Direct SMS if WhatsApp fails
- Includes access codes and basic instructions

## Status Tracking

### Notification Statuses
- **Pending**: Scheduled but not yet sent
- **Sent**: Successfully delivered
- **Failed**: Delivery failed (can be retried)
- **Cancelled**: Manually cancelled

### Automatic Behaviors
- **Past Due**: If scheduled time is in the past (arrival < 48 hours), sends immediately
- **Retry Logic**: Failed notifications can be manually retried from admin interface
- **Error Logging**: Detailed error messages stored for troubleshooting

## Configuration

### Timing
The 48-hour scheduling is hardcoded but can be modified in:
`reservations/notification_scheduler.py` - Line with `timedelta(hours=48)`

### Notification Types
Currently schedules:
- Check-in email
- Check-in WhatsApp

Additional types can be added by modifying the `NOTIFICATION_TYPE_CHOICES` in `models.py`

## Monitoring

### Log Output
The management command outputs processing results:
```
📋 Found 3 pending notifications ready to send
✅ Sent Check-in Email to John Smith
✅ Sent Check-in WhatsApp to Jane Doe
❌ Failed to send Check-in Email to Bob Johnson
📊 Processing complete: 2 sent, 1 failed out of 3 processed
```

### Dashboard Monitoring
- View real-time status of all notifications
- Monitor for failed deliveries requiring attention
- Track notification volume and success rates

## Troubleshooting

### Common Issues

**Notifications Not Sending**
- Check cron job is running: `sudo service cron status`
- Verify project paths in crontab
- Check log files for errors

**Failed Email Notifications**
- Verify Django email settings
- Check SMTP configuration
- Review email template variables

**Failed WhatsApp/SMS**
- Check Twilio credentials and phone numbers
- Verify WhatsApp template approval status
- Review temporary code generation system

### Manual Testing
```bash
# Test the command manually
python manage.py process_scheduled_notifications --verbose

# Check scheduled notifications in Django admin or dashboard
```

## Migration from Old System

Existing check-ins are not affected. The new scheduling system only applies to:
- New guest self check-ins (scheduled 48 hours before arrival)
- Admin check-ins continue immediate sending (no change)

No data migration is required as this is a new feature that enhances the existing flow.
