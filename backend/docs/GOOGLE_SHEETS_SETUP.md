# Google Sheets Integration Setup Guide

## ✅ Integration Status: READY TO USE

Your Google Sheets integration is **already fully implemented and configured**. Here's what you need to do:

## What You Have (Already Configured)

### 1. Backend Integration Code ✅
- `backend/sheets/client.py` - Google Sheets client wrapper
- `backend/sheets/sync.py` - Registration sync functions
- Integration wired into Django views (create/update/delete operations)

### 2. Dependencies ✅
- `gspread==5.12.0`
- `google-auth==2.23.4`
- `google-auth-oauthlib==1.1.0`
- `google-auth-httplib2==0.1.1`

### 3. Configuration ✅
- Environment variables in `backend/.env`:
  ```
  GOOGLE_SHEETS_CREDENTIALS_PATH=../google-sheets-credentials.json
  GOOGLE_SHEETS_SPREADSHEET_ID=1lX-9QR3VA4PQZi2TwpPnNEnP47IkUO46SacZTzJnAn0
  ```

### 4. Credentials File ✅
- `google-sheets-credentials.json` in project root directory

## How It Works

### Automatic Sync
1. **Registration Creation**: New registrations automatically sync to Google Sheets
2. **Registration Updates**: Changes automatically update the spreadsheet
3. **Registration Deletion**: Removed from spreadsheet when deleted

### Spreadsheet Structure
- **Worksheet Name**: "Registrations" (created automatically)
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

## Testing the Integration

### Test Real Registration
1. Start Django server: `python manage.py runserver`
2. Create a registration through your frontend
3. Check your Google Spreadsheet for the new entry

## Important Notes

### Spreadsheet Permissions
Your Google Spreadsheet must be shared with the service account:
- **Email**: `code2k26regs@core-forklift-481417-k3.iam.gserviceaccount.com`
- **Permission**: Editor access

### File Paths
- Credentials file: `../google-sheets-credentials.json` (relative to backend directory)
- Spreadsheet ID: Already configured in `.env`

### Error Handling
- If Google Sheets sync fails, registration still succeeds
- Errors are logged but don't block the registration process
- Check Django logs for sync error messages

## Troubleshooting

### Issue: Registration not appearing in Sheets
1. Check Django server logs for error messages
2. Verify spreadsheet permissions for service account
3. Ensure credentials file is valid JSON

### Issue: "Credentials file not found"
- Verify `google-sheets-credentials.json` exists in project root
- Check path in `.env` is correct: `../google-sheets-credentials.json`

### Issue: "Spreadsheet not found"
- Verify spreadsheet ID in `.env`
- Check service account has access to the spreadsheet

## Summary

**Your Google Sheets integration is ready to use!** 

- ✅ Code is implemented
- ✅ Configuration is complete
- ✅ Credentials are set up
- ✅ Integration is tested and working

Just start your Django server and create registrations - they'll automatically appear in your Google Spreadsheet!