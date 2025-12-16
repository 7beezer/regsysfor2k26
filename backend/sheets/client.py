"""
Google Sheets client wrapper.
"""
import os
import gspread
from google.oauth2.service_account import Credentials
from django.conf import settings


def get_sheets_client():
    """
    Get authenticated Google Sheets client.
    Returns None if credentials are not configured.
    """
    credentials_path = settings.GOOGLE_SHEETS_CREDENTIALS_PATH
    
    if not credentials_path or not os.path.exists(credentials_path):
        return None
    
    try:
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        creds = Credentials.from_service_account_file(credentials_path, scopes=scope)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to initialize Google Sheets client: {str(e)}")
        return None


def get_spreadsheet():
    """
    Get the spreadsheet object.
    Returns None if not configured.
    """
    client = get_sheets_client()
    if not client:
        return None
    
    spreadsheet_id = settings.GOOGLE_SHEETS_SPREADSHEET_ID
    if not spreadsheet_id:
        return None
    
    try:
        return client.open_by_key(spreadsheet_id)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to open spreadsheet: {str(e)}")
        return None


