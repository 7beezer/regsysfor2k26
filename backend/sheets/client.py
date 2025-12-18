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
    Supports both file path and JSON string from environment variable.
    """
    credentials_path = settings.GOOGLE_SHEETS_CREDENTIALS_PATH
    credentials_json = settings.GOOGLE_SHEETS_CREDENTIALS_JSON
    
    try:
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        
        # Try JSON credentials first (for Railway deployment)
        if credentials_json:
            import json
            credentials_dict = json.loads(credentials_json)
            creds = Credentials.from_service_account_info(credentials_dict, scopes=scope)
            client = gspread.authorize(creds)
            return client
        
        # Fall back to file path (for local development)
        if credentials_path and os.path.exists(credentials_path):
            creds = Credentials.from_service_account_file(credentials_path, scopes=scope)
            client = gspread.authorize(creds)
            return client
        
        # No credentials configured
        return None
        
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


