# Hybrid Calendar Sync + Webhook Approach

This implementation provides a hybrid approach where you:
1. **Use calendar sync for initial data** - Get all existing reservations from your calendar
2. **Use webhooks for real-time updates** - Handle changes and cancellations via Make.com webhooks

## How It Works

### Phase 1: Initial Calendar Sync
- Run your existing calendar sync to populate the database with all current reservations
- This gives you a complete baseline of all reservations

### Phase 2: Webhook Updates
- Make.com sends webhooks when reservations change
- Your system automatically updates the database
- No need to re-sync the entire calendar for every change

## Benefits

✅ **Fast initial setup** - One-time calendar sync gets all data  
✅ **Real-time updates** - Webhooks provide instant updates  
✅ **Efficient** - Only process changes, not entire calendar  
✅ **Reliable** - Webhooks ensure no missed updates  
✅ **Hybrid** - Best of both worlds  

## Setup Instructions

### 1. Initial Calendar Sync
```bash
# Run your existing calendar sync to get initial data
python test_webhook_hybrid.py
```

### 2. Configure Make.com Webhook
In Make.com, set up a webhook that sends data to:
```
https://yourdomain.com/reservations/webhook/
```

**Webhook Configuration:**
- **Method**: POST
- **Content-Type**: application/json
- **Trigger**: When reservation status changes
- **Data**: Send the reservation data in the format you showed

### 3. Test the Webhook
```bash
# Test the hybrid approach
python test_webhook_hybrid.py
```

## Webhook Data Processing

The system automatically:

1. **Detects reservation state** from webhook data
2. **Routes to appropriate handler**:
   - `confirmed` → Create new reservation
   - `date changed` → Update existing reservation
   - `cancelled` → Mark as cancelled
   - `completed` → Mark as completed

3. **Updates database fields**:
   - Guest information
   - Dates and nights
   - Pricing
   - Status
   - Last synced timestamp

## API Endpoint

**URL**: `/reservations/webhook/`  
**Method**: POST  
**Authentication**: None (CSRF exempt for webhook compatibility)

**Response Format**:
```json
{
    "status": "success",
    "message": "Webhook update processed successfully",
    "action": "update",
    "reservation_state": "confirmed"
}
```

## 📋 **Webhook Data Format Examples**

### **1. New Reservation Created (confirmed)**
```json
{
  "{\"reservation_id\":\"5013615\",\"reservation_state\":\"confirmed\",\"source\":\"Online Booking\",\"currency\":\"gbp\",\"made_by\":\"system@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":\"New online booking\",\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton\",\"email\":\"sophie@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
    "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-18\",\"leaving\":\"2025-12-19\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
  }
}
```

### **2. Reservation Updated (date changed)**
```json
{
  "{\"reservation_id\":\"5013615\",\"reservation_state\":\"date changed\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":\"Date modified\",\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton Updated\",\"email\":\"sophie.updated@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
    "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"confirmed\",\"cancellation_date\":null,\"cancellation_reason\":\"unknown\",\"arriving\":\"2025-12-20\",\"leaving\":\"2025-12-22\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
  }
}
```

### **3. Reservation Cancelled**
```json
{
  "{\"reservation_id\":\"5013615\",\"reservation_state\":\"cancelled\",\"source\":\"Direct Manual\",\"currency\":\"gbp\",\"made_by\":\"bookings@theluxuryinn.com\",\"reservation_created_on\":\"2025-08-23T18:41:25.000 01:00\",\"property_name\":\"The Luxury Inn\",\"property_subdomain\":\"theluxuryinn\",\"private_notes\":\"Guest cancelled\",\"cost_of_bookings\":135.0,\"total_before_payments\":135.0,\"total_payments\":0.0,\"total_refunds\":0.0,\"total_outstanding\":135.0,\"booker\":{\"booker_id\":3728232,\"first_name\":\"Sophie\",\"surname\":\"Fenton\",\"full_name\":\"Sophie Fenton\",\"email\":\"sophie@gmail.com\",\"phone\":\"07875932337\",\"address_line_1\":\"Apartment 1002\",\"address_line_2\":\"5 Eastfields Avenue\",\"town\":\"London\",\"county\":\"London\",\"postcode\":\"SW18 1JY\",\"country\":\"United Kingdom\"},\"bookings\":": {
    "{\"booking_id\":5643330,\"date_of_booking\":\"2025-08-23T18:41:25.000 01:00\",\"staying_in\":\"Room One\",\"status\":\"cancelled\",\"cancellation_date\":\"2025-08-24T10:00:00.000 01:00\",\"cancellation_reason\":\"Guest request\",\"arriving\":\"2025-12-20\",\"leaving\":\"2025-12-22\",\"nights\":2,\"booking_cost\":270.0,\"rate_type\":\"20% Special Deal\",\"adults\":2,\"total_nights\":2,\"property_name\":\"Room One\",\"property_id\":24101,\"property_ref\":\"unknown\",\"checked_in\":null,\"checked_out\":null,\"guests\":\"\"}": ""
  }
}
```

## Data Flow

```
Make.com → Webhook → Django View → Calendar Processor → Database
    ↓
Reservation Updated/Cancelled in Real-time
```

## Error Handling

- **Invalid JSON**: Returns 400 with error message
- **Missing Data**: Logs error and continues
- **Reservation Not Found**: Logs warning (could create new if needed)
- **Processing Errors**: Returns 500 with error details

## Monitoring

The system tracks:
- Calendar sync statistics
- Webhook update counts
- Webhook cancellation counts
- Error counts

View stats in the sync summary output.

## Troubleshooting

### Webhook Not Working
1. Check webhook URL is correct
2. Verify Make.com is sending POST requests
3. Check Django logs for errors
4. Test with the sample data in `test_webhook_hybrid.py`

### Data Not Updating
1. Verify reservation exists in database
2. Check webhook data format matches expected structure
3. Ensure `reservation_id` and `room_name` match existing records

### Calendar Sync Issues
1. Check `events.json` file exists
2. Verify calendar data format
3. Run sync manually to see detailed output

## Next Steps

1. **Test locally** with the provided test script
2. **Configure Make.com** webhook with your domain
3. **Set up triggers** for reservation changes
4. **Monitor logs** to ensure webhooks are working
5. **Scale up** by adding more webhook triggers as needed

## Files Modified

- `reservations/services/calendar_processor.py` - Added webhook processing methods
- `reservations/views.py` - Added webhook endpoint
- `reservations/urls.py` - Added webhook URL
- `test_webhook_hybrid.py` - Test script for the hybrid approach

## Support

If you encounter issues:
1. Check the Django logs for detailed error messages
2. Verify webhook data format matches the expected structure
3. Test with the sample data to isolate issues
4. Ensure your database has the required fields and constraints
