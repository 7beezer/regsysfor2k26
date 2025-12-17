# Enhanced Google Sheets Integration Guide

## Overview

The CODE2K26 registration system now features enhanced Google Sheets integration that provides both backward compatibility and new event-specific worksheets. This guide explains the new functionality and how to use it.

## Features

### 1. Main Registration Worksheet (Backward Compatibility)
- **Worksheet Name**: `Registrations`
- **Purpose**: Maintains the existing registration overview
- **Contents**: All registration data with events and participants summary
- **Columns**:
  - Registration ID
  - School Code
  - School Name
  - Teacher In-Charge Email
  - Teacher Name
  - Teacher Mobile
  - Created At
  - Updated At
  - Events
  - Participants with Grades

### 2. Event-Specific Worksheets (New Feature)
- **Worksheet Names**: Named exactly after each event (e.g., "AI in Fashion", "RoboWars", "Filmmaking")
- **Purpose**: Detailed participant lists for each event with grades
- **Contents**: Individual participants registered for specific events
- **Columns**:
  - Registration ID
  - School Code
  - School Name
  - Teacher In-Charge Email
  - Teacher Name
  - Teacher Mobile
  - Participant Name
  - Grade
  - Created At
  - Updated At

## Benefits

1. **Better Organization**: Each event has its own dedicated worksheet
2. **Grade Information**: Easy to see participant grades for each event
3. **Teacher Contact**: Teacher details included for event-specific communication
4. **Backward Compatibility**: Existing integrations continue to work
5. **Real-time Sync**: New registrations automatically appear in relevant event worksheets

## Setup

### Prerequisites
- Google Sheets credentials properly configured
- Django project settings include Google Sheets configuration
- Existing events populated in the database

### Initial Setup for Existing Data

If you have existing registrations and want to populate the event worksheets:

```bash
cd backend
python manage.py sync_event_sheets
```

This command will:
- Create worksheets for each unique event found in existing registrations
- Sync all participants to their respective event worksheets
- Maintain the main "Registrations" worksheet

### Dry Run
To see what would be synced without making changes:

```bash
python manage.py sync_event_sheets --dry-run
```

## How It Works

### Automatic Sync
When a new registration is created or updated:
1. Data is synced to the main "Registrations" worksheet (maintains compatibility)
2. Participant data is synced to each relevant event worksheet
3. Each participant appears in their event's dedicated worksheet with full details

### Manual Sync
Use the management command to sync existing data:
```bash
python manage.py sync_event_sheets
```

## Event Worksheet Structure

Each event worksheet contains:

| Column | Description |
|--------|-------------|
| Registration ID | Unique identifier for the registration |
| School Code | Short code for the school |
| School Name | Full name of the school |
| Teacher In-Charge Email | Contact email for the teacher |
| Teacher Name | Name of the teacher in-charge |
| Teacher Mobile | Contact mobile number |
| Participant Name | Name of the participant |
| Grade | Participant's grade (1-12) |
| Created At | Registration creation timestamp |
| Updated At | Last update timestamp |

## Example Event Worksheets

### "AI in Fashion" Worksheet
Contains all participants registered for the "AI in Fashion" event with their grades and school details.

### "RoboWars" Worksheet  
Contains all participants registered for the "RoboWars" event with their grades and school details.

## Troubleshooting

### Common Issues

1. **Worksheet Not Created**
   - Check Google Sheets credentials
   - Verify event names in database match expected names
   - Check logs for specific error messages

2. **Data Not Syncing**
   - Verify Google Sheets API permissions
   - Check if spreadsheet ID is correctly configured
   - Look for timeout errors in logs

3. **Duplicate Entries**
   - The system handles updates automatically
   - If duplicates appear, check for registration ID conflicts
   - Use the management command to clean up

### Logs
Check Django logs for detailed sync information:
- Successful syncs are logged with INFO level
- Errors are logged with ERROR level
- Timeout issues are specifically logged

## API Integration

The enhanced sync is automatically used when:
- Creating new registrations
- Updating existing registrations
- Deleting registrations

No code changes are required in existing applications - the enhanced functionality is backward compatible.

## Performance Considerations

- Event worksheets are created on-demand when first needed
- Sync operations include timeout protection (15 seconds)
- Bulk operations log progress every 10 registrations
- The system handles large datasets efficiently

## Migration from Old System

### For New Installations
- The enhanced system is used by default
- Event worksheets are created automatically as registrations come in

### For Existing Installations
- Run `python manage.py sync_event_sheets` once to populate event worksheets
- Existing "Registrations" worksheet continues to work normally
- New registrations will automatically use both worksheets

## Security

- Google Sheets credentials are handled securely through Django settings
- API access is controlled through Google Cloud Console
- No sensitive data is logged in plain text
- Timeout protection prevents hanging operations

## Support

For issues or questions:
1. Check Django application logs
2. Verify Google Sheets configuration
3. Test with `--dry-run` flag first
4. Review this documentation for common solutions