# Excel Import Feature for Reservations

This feature allows you to import reservation data from Excel files directly into your hotel reservation system.

## Features

- **Excel File Upload**: Support for .xlsx and .xls files
- **Automatic Field Mapping**: Maps Excel columns to reservation model fields
- **Duplicate Detection**: Automatically skips reservations with existing booking IDs
- **Data Validation**: Validates required fields and data formats
- **Import Results**: Detailed feedback on import success, errors, and skipped items
- **Flexible Date Parsing**: Handles multiple date formats automatically

## Required Excel Columns

Your Excel file must contain these **required columns** (headers should start from row 2):

| Excel Column | Required | Description |
|--------------|----------|-------------|
| **Booking ID** | ✅ | Unique booking identifier |
| **Reservation ID** | ✅ | Reservation reference number (auto-prefixed with "R_") |
| **First Name** | ✅ | Guest's first name |
| **Surname** | ✅ | Guest's surname |
| **Arriving** | ✅ | Check-in date |
| **Leaving** | ✅ | Check-out date |

## Optional Excel Columns

These columns will be imported if present:

| Excel Column | Maps To | Description |
|--------------|----------|-------------|
| Email | `email` | Guest's email address |
| Phone | `phone` | Guest's phone number |
| Staying in | `room_name` | Room or accommodation name |
| Nights | `nights` | Number of nights staying |
| Booking Cost | `price` | Total booking cost |
| Rate Type | `rate_type` | Type of rate applied |
| Adults | `occupancy` | Number of adults |
| Status | `status` | Reservation status |
| Property Name | `location` | Property or location name |
| Additional Items | `description` | Additional notes or items |

## How to Use

### 1. Access the Import Feature

1. Go to **Reservations** → **All Reservations**
2. Click the **"Import from Excel"** button (green button with Excel icon)

### 2. Upload Your Excel File

1. Click **"Choose File"** and select your Excel file
2. Ensure the file is in .xlsx or .xls format
3. File size must be less than 10MB
4. Click **"Import Reservations"**

### 3. Review Import Results

After import, you'll see:
- **Total rows processed**
- **Successfully imported** count
- **Skipped duplicates** count
- **Error count** (if any)
- **Detailed error messages** (expandable)
- **List of imported reservations** (expandable)

## Excel File Format Requirements

### Header Row
- Headers must be in **row 2** (as specified in your Excel structure)
- Column names must match exactly (case-sensitive)

### Data Rows
- Data starts from **row 3**
- Empty rows are automatically skipped
- Missing required fields will cause import errors

### Date Formats Supported
- YYYY-MM-DD (2024-01-15)
- DD/MM/YYYY (15/01/2024)
- MM/DD/YYYY (01/15/2024)
- DD-MM-YYYY (15-01-2024)
- YYYY/MM/DD (2024/01/15)

### Price Formats Supported
- Numbers: 200.00, 150
- Currency strings: $200.00, €150, £100.50
- Commas: 1,200.00

## Field Mapping

The system automatically maps Excel columns to reservation fields:

**Note**: The Reservation ID from your Excel will automatically have "R_" prefixed when stored in the database.

```python
DEFAULT_MAPPINGS = {
    'booking_id': 'Booking ID',
    'reservation_id': 'Reservation ID', 
    'guest_name': 'First Name + Surname',  # Combined field
    'email': 'Email',
    'phone': 'Phone',
    'room_name': 'Staying in',
    'nights': 'Nights',
    'dtstart': 'Arriving',
    'dtend': 'Leaving',
    'price': 'Booking Cost',
    'rate_type': 'Rate Type',
    'occupancy': 'Adults',
    'status': 'Status',
    'location': 'Property Name',
    'description': 'Additional Items',
}
```

## Error Handling

### Common Import Errors
1. **Missing required columns**: Ensure all required columns are present
2. **Invalid date formats**: Use supported date formats
3. **File size too large**: Keep files under 10MB
4. **Invalid file format**: Use .xlsx or .xls files only

### Duplicate Handling
- Reservations with existing `booking_id` values are automatically skipped
- No duplicate reservations will be created
- Skipped count is shown in import results

## Testing the Feature

### 1. Run the Test Script
```bash
python test_excel_import.py
```

This will:
- Create a sample Excel file
- Test the import functionality
- Verify all components work correctly

### 2. Manual Testing
1. Create a small Excel file with sample data
2. Use the import feature in the web interface
3. Verify reservations are created correctly
4. Check import results and error handling

## Technical Details

### Dependencies
- `pandas` - Excel file processing
- `openpyxl` - .xlsx file support
- `xlrd` - .xls file support

### Files Created/Modified
- `reservations/forms.py` - ExcelImportForm
- `reservations/services/excel_import.py` - Import service
- `reservations/views.py` - Import view
- `reservations/urls.py` - URL routing
- `reservations/templates/reservations/excel_import.html` - Import template
- `reservations/templates/reservations/reservations_list.html` - Added import button

### Database Impact
- New reservations are added to the `Reservation` model
- Existing data is not modified
- Duplicate `booking_id` values are prevented by model constraints

## Troubleshooting

### Import Fails
1. Check file format (.xlsx or .xls)
2. Verify file size (< 10MB)
3. Ensure headers are in row 1
4. Check required columns are present

### Data Not Imported
1. Review error messages in import results
2. Check date formats in your Excel file
3. Verify column names match exactly
4. Ensure no empty required fields

### Performance Issues
1. Break large files into smaller chunks
2. Remove unnecessary columns
3. Clean data before import
4. Check server resources

## Support

If you encounter issues:
1. Check the import results for specific error messages
2. Verify your Excel file format matches requirements
3. Test with the sample data first
4. Review the Django logs for detailed error information
