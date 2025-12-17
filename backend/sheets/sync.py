"""
Sync registration data to Google Sheets with improved error handling.
"""
from django.conf import settings
from .client import get_spreadsheet
import logging
import time
import threading

logger = logging.getLogger(__name__)

# Add timeout protection for sheet operations
SHEET_OPERATION_TIMEOUT = 15


class SheetTimeoutError(Exception):
    """Exception raised when sheet operation times out."""
    pass


def timeout_operation(func, *args, **kwargs):
    """Execute a sheet operation with timeout protection."""
    result = {'error': None, 'data': None}
    
    def worker():
        try:
            result['data'] = func(*args, **kwargs)
        except Exception as e:
            result['error'] = e
    
    thread = threading.Thread(target=worker)
    thread.daemon = True
    thread.start()
    thread.join(timeout=SHEET_OPERATION_TIMEOUT)
    
    if thread.is_alive():
        raise SheetTimeoutError(f"Sheet operation timed out after {SHEET_OPERATION_TIMEOUT} seconds")
    
    if result['error']:
        raise result['error']
    
    return result['data']


def get_or_create_worksheet(spreadsheet, worksheet_name='Registrations'):
    """Get or create the worksheet with timeout protection."""
    try:
        def _get_worksheet():
            try:
                worksheet = spreadsheet.worksheet(worksheet_name)
                return worksheet
            except Exception:
                # Create worksheet if it doesn't exist
                worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=1000, cols=20)
                # Add header row
                headers = [
                    'Registration ID', 'School Code', 'School Name', 'Teacher In-Charge Email',
                    'Teacher Name', 'Teacher Mobile', 'Created At', 'Updated At',
                    'Events', 'Participants with Grades'
                ]
                worksheet.append_row(headers)
                return worksheet
        
        return timeout_operation(_get_worksheet)
    except SheetTimeoutError:
        logger.error(f"Timeout while getting/creating worksheet {worksheet_name}")
        raise
    except Exception as e:
        logger.error(f"Failed to get/create worksheet {worksheet_name}: {str(e)}")
        raise


def format_participants(registration):
    """Format participants data for spreadsheet with grades."""
    events_data = {}
    try:
        for participant in registration.participants.select_related('event').all():
            event_name = participant.event.name
            if event_name not in events_data:
                events_data[event_name] = []
            # Include grade information with participant name
            participant_str = f"{participant.name} (Grade {participant.grade})"
            events_data[event_name].append(participant_str)
        
        events_str = ', '.join(events_data.keys())
        participants_str = '; '.join([
            f"{event}: {', '.join(participants)}"
            for event, participants in events_data.items()
        ])
        
        return events_str, participants_str
    except Exception as e:
        logger.error(f"Failed to format participants for registration {registration.registration_id}: {str(e)}")
        return '', ''


def find_registration_row(worksheet, registration_id):
    """Find the row number for a registration ID with timeout protection."""
    try:
        def _find_row():
            try:
                cell = worksheet.find(registration_id)
                return cell.row
            except Exception:
                return None
        
        return timeout_operation(_find_row)
    except SheetTimeoutError:
        logger.error(f"Timeout while finding registration row for {registration_id}")
        return None
    except Exception as e:
        logger.error(f"Failed to find registration row for {registration_id}: {str(e)}")
        return None


def sync_registration_to_sheets(registration):
    """
    Sync a registration to Google Sheets with comprehensive error handling.
    Creates a new row or updates existing row.
    """
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            logger.warning("Google Sheets not configured, skipping sync")
            return
        
        worksheet = get_or_create_worksheet(spreadsheet)
        events_str, participants_str = format_participants(registration)
        
        row_data = [
            registration.registration_id,
            registration.school_code,
            registration.school_name,
            registration.school_email,
            registration.teacher_name,
            registration.teacher_mobile,
            registration.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            registration.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            events_str,
            participants_str,
        ]
        
        # Check if registration already exists
        row_num = find_registration_row(worksheet, registration.registration_id)
        
        def _sync_operation():
            if row_num:
                # Update existing row (skip header row)
                worksheet.update(f'A{row_num}:J{row_num}', [row_data])
            else:
                # Append new row
                worksheet.append_row(row_data)
        
        try:
            timeout_operation(_sync_operation)
            logger.info(f"Successfully synced registration {registration.registration_id} to Sheets")
        except SheetTimeoutError:
            logger.error(f"Timeout while syncing registration {registration.registration_id} to Sheets")
        except Exception as e:
            logger.error(f"Failed to sync registration {registration.registration_id} to Sheets: {str(e)}")
        
    except Exception as e:
        logger.error(f"Failed to sync registration {registration.registration_id} to Sheets: {str(e)}", exc_info=True)


def delete_registration_from_sheets(registration):
    """Delete a registration from Google Sheets with error handling."""
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            logger.warning("Google Sheets not configured, skipping delete")
            return
        
        def _delete_operation():
            try:
                worksheet = spreadsheet.worksheet('Registrations')
                row_num = find_registration_row(worksheet, registration.registration_id)
                
                if row_num:
                    worksheet.delete_rows(row_num)
                    logger.info(f"Successfully deleted registration {registration.registration_id} from Sheets")
            except Exception as e:
                logger.error(f"Failed to delete registration from Sheets: {str(e)}")
                raise
        
        try:
            timeout_operation(_delete_operation)
        except SheetTimeoutError:
            logger.error(f"Timeout while deleting registration {registration.registration_id} from Sheets")
        except Exception as e:
            logger.error(f"Failed to delete registration {registration.registration_id} from Sheets: {str(e)}", exc_info=True)
        
    except Exception as e:
        logger.error(f"Failed to delete registration {registration.registration_id} from Sheets: {str(e)}", exc_info=True)
