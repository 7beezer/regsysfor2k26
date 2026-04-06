"""
Enhanced Google Sheets sync with separate worksheets for each event.
Maintains backward compatibility with the existing Registrations worksheet
while adding event-specific worksheets with participant details.
Includes rate limiting and batch operations to avoid API quota issues.
"""
from django.conf import settings
from django.utils import timezone
from .client import get_spreadsheet
import logging
import time
import threading
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Add timeout protection for sheet operations
SHEET_OPERATION_TIMEOUT = 15

# Rate limiting configuration
MIN_REQUESTS_INTERVAL = 1.0  # Minimum 1 second between requests
MAX_RETRIES = 3
RETRY_BACKOFF_FACTOR = 2
DELETE_REQUEST_INTERVAL = 2.0  # Longer interval for delete operations to avoid rate limiting


class SheetTimeoutError(Exception):
    """Exception raised when sheet operation times out."""
    pass


class SheetRateLimitError(Exception):
    """Exception raised when rate limit is exceeded."""
    pass


# Global rate limiting
_last_request_time = 0
_request_lock = threading.Lock()


def rate_limited_operation(func, *args, **kwargs):
    """Execute a sheet operation with rate limiting."""
    global _last_request_time
    
    with _request_lock:
        current_time = time.time()
        time_since_last = current_time - _last_request_time
        
        if time_since_last < MIN_REQUESTS_INTERVAL:
            sleep_time = MIN_REQUESTS_INTERVAL - time_since_last
            # logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)
        
        _last_request_time = time.time()
    
    return func(*args, **kwargs)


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


def retry_with_backoff(func, max_retries=MAX_RETRIES, backoff_factor=RETRY_BACKOFF_FACTOR, *args, **kwargs):
    """Execute a function with exponential backoff retry logic."""
    for attempt in range(max_retries + 1):
        try:
            return rate_limited_operation(func, *args, **kwargs)
        except Exception as e:
            error_str = str(e).lower()
            
            # Check for rate limit or quota exceeded
            if any(keyword in error_str for keyword in ['quota', 'rate limit', '429', 'resource_exhausted']):
                if attempt < max_retries:
                    wait_time = (backoff_factor ** attempt)
                    logger.warning(f"Rate limit hit, retrying in {wait_time} seconds (attempt {attempt + 1}/{max_retries + 1})")
                    time.sleep(wait_time)
                    continue
                else:
                    raise SheetRateLimitError(f"Rate limit exceeded after {max_retries} retries: {str(e)}")
            
            # For other errors, don't retry
            if attempt == max_retries:
                raise
            
            logger.warning(f"Operation failed, retrying in 1 second (attempt {attempt + 1}/{max_retries + 1}): {str(e)}")
            time.sleep(1)
    
    raise Exception("Max retries exceeded")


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
                return worksheet
        
        return timeout_operation(_get_worksheet)
    except SheetTimeoutError:
        logger.error(f"Timeout while getting/creating worksheet {worksheet_name}")
        raise
    except Exception as e:
        logger.error(f"Failed to get/create worksheet {worksheet_name}: {str(e)}")
        raise


def get_or_create_event_worksheet(spreadsheet, event_name):
    """Get or create a worksheet for a specific event."""
    try:
        def _get_event_worksheet():
            try:
                worksheet = spreadsheet.worksheet(event_name)
                return worksheet
            except Exception:
                # Create event worksheet if it doesn't exist
                worksheet = spreadsheet.add_worksheet(title=event_name, rows=1000, cols=10)
                
                # Add header row for event worksheet
                headers = [
                    'Registration ID', 'School Code', 'School Name', 
                    'Teacher In-Charge Email', 'Teacher Name', 'Teacher Mobile',
                    'Participant Name', 'Grade', 'Created At', 'Updated At'
                ]
                worksheet.append_row(headers)
                return worksheet
        
        return timeout_operation(_get_event_worksheet)
    except SheetTimeoutError:
        logger.error(f"Timeout while getting/creating event worksheet {event_name}")
        raise
    except Exception as e:
        logger.error(f"Failed to get/create event worksheet {event_name}: {str(e)}")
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
        logger.error(f"Failed to format participants for registration {registration.school_code}: {str(e)}")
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


def find_participant_row(worksheet, registration_id, participant_name):
    """Find the row number for a participant in an event worksheet with timeout protection."""
    try:
        def _find_participant_row():
            try:
                # First find the registration ID column
                registration_col = None
                headers = worksheet.get_values(range_name='1:1')[0]
                for i, header in enumerate(headers):
                    if header == 'Registration ID':
                        registration_col = i + 1
                        break
                
                if not registration_col:
                    return None
                
                # Find all rows with the registration ID
                all_values = worksheet.get_values()
                for row_num, row in enumerate(all_values, 1):
                    if len(row) >= registration_col and row[registration_col - 1] == registration_id:
                        # Check if this is the participant row by matching participant name
                        if len(row) > 6 and row[6] == participant_name:  # Participant name is in column 7 (index 6)
                            return row_num
                return None
            except Exception:
                return None
        
        return timeout_operation(_find_participant_row)
    except SheetTimeoutError:
        logger.error(f"Timeout while finding participant row for {registration_id} - {participant_name}")
        return None
    except Exception as e:
        logger.error(f"Failed to find participant row for {registration_id} - {participant_name}: {str(e)}")
        return None


def remove_registration_from_event_sheets(registration):
    """Remove all entries for a registration from event worksheets (used before re-adding)."""
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            logger.warning("Google Sheets not configured, skipping event sheet cleanup")
            return
        
        logger.debug(f"Removing registration {registration.school_code} from event worksheets before re-sync")
        
        # Get all worksheets and find event worksheets
        worksheets = spreadsheet.worksheets()
        total_removed = 0
        
        for worksheet in worksheets:
            worksheet_title = worksheet.title
            
            # Skip the main Registrations worksheet
            if worksheet_title == 'Registrations':
                continue
            
            # This could be an event worksheet - try to delete participant rows
            try:
                # Get all rows with the registration ID
                all_values = worksheet.get_values()
                rows_to_delete = []
                
                for row_num, row in enumerate(all_values, 1):
                    if len(row) > 0 and row[0] == registration.school_code:
                        rows_to_delete.append(row_num)
                
                # Delete rows in reverse order to maintain correct indices
                removed_from_worksheet = 0
                for row_num in reversed(rows_to_delete):
                    try:
                        def _delete_event_operation():
                            worksheet.delete_rows(row_num)
                        
                        def _retry_delete_event():
                            return timeout_operation(_delete_event_operation)
                        retry_with_backoff(_retry_delete_event, backoff_factor=1.5)
                        removed_from_worksheet += 1
                        total_removed += 1
                        
                        # Add extra delay between delete operations to avoid rate limiting
                        if row_num != rows_to_delete[0]:  # Don't delay after the last delete
                            time.sleep(DELETE_REQUEST_INTERVAL)
                            
                    except Exception as e:
                        logger.error(f"Failed to delete row {row_num} from {worksheet_title}: {str(e)}")
                
                if removed_from_worksheet > 0:
                    logger.debug(f"Removed {removed_from_worksheet} rows for registration {registration.school_code} from {worksheet_title}")
                elif len(rows_to_delete) > 0:
                    logger.warning(f"Found {len(rows_to_delete)} rows for registration {registration.school_code} in {worksheet_title} but failed to delete them")
                    
            except Exception as e:
                logger.error(f"Failed to process worksheet {worksheet_title} for registration {registration.school_code}: {str(e)}")
        
        if total_removed > 0:
            logger.debug(f"Successfully removed total of {total_removed} participant rows for registration {registration.school_code} from event sheets")
        else:
            logger.debug(f"No participant rows found for registration {registration.school_code} in event sheets")
        
    except Exception as e:
        logger.error(f"Failed to remove registration {registration.school_code} from event sheets: {str(e)}", exc_info=True)


def sync_registration_to_main_sheet(registration):
    """Sync registration to the main Registrations worksheet (backward compatibility)."""
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            logger.warning("Google Sheets not configured, skipping main sheet sync")
            return
        
        worksheet = get_or_create_worksheet(spreadsheet)
        
        # Add headers if this is a new worksheet
        if worksheet.row_values(1) == []:
            headers = [
                'Registration ID', 'School Code', 'School Name', 'Teacher In-Charge Email',
                'Teacher Name', 'Teacher Mobile', 'Created At', 'Updated At',
                'Events', 'Participants with Grades'
            ]
            worksheet.append_row(headers)
        
        events_str, participants_str = format_participants(registration)
        
        row_data = [
            registration.school_code,
            registration.school_code,
            registration.school_name,
            registration.school_email,
            registration.teacher_name,
            registration.teacher_mobile,
            timezone.localtime(registration.created_at).strftime('%Y-%m-%d %H:%M:%S'),
            timezone.localtime(registration.updated_at).strftime('%Y-%m-%d %H:%M:%S'),
            events_str,
            participants_str,
        ]
        
        # Check if registration already exists
        row_num = find_registration_row(worksheet, registration.school_code)
        
        def _sync_main_operation():
            if row_num:
                # Update existing row (skip header row)
                worksheet.update(f'A{row_num}:J{row_num}', [row_data])
            else:
                # Append new row
                worksheet.append_row(row_data)
        
        try:
            # Use retry with backoff for rate limiting
            def _retry_sync_main():
                return timeout_operation(_sync_main_operation)
            retry_with_backoff(_retry_sync_main)
            logger.debug(f"Successfully synced registration {registration.school_code} to main sheet")
        except SheetRateLimitError as e:
            logger.error(f"Rate limit exceeded for registration {registration.school_code} to main sheet: {str(e)}")
        except SheetTimeoutError:
            logger.error(f"Timeout while syncing registration {registration.school_code} to main sheet")
        except Exception as e:
            logger.error(f"Failed to sync registration {registration.school_code} to main sheet: {str(e)}")
        
    except Exception as e:
        logger.error(f"Failed to sync registration {registration.school_code} to main sheet: {str(e)}", exc_info=True)


def sync_registration_to_event_sheets(registration):
    """
    Sync registration participants to their respective event worksheets.
    
    This function uses a "clean slate" approach:
    1. Remove all existing entries for this registration from all event worksheets
    2. Add current participants to their appropriate event worksheets
    
    This ensures no duplicates and handles event changes properly.
    """
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            logger.warning("Google Sheets not configured, skipping event sheets sync")
            return
        
        # Step 1: Remove all existing entries for this registration from event worksheets
        remove_registration_from_event_sheets(registration)
        
        # Step 2: Add current participants to their event worksheets
        # Group participants by event
        participants_by_event = {}
        for participant in registration.participants.select_related('event').all():
            event_name = participant.event.name
            if event_name not in participants_by_event:
                participants_by_event[event_name] = []
            participants_by_event[event_name].append(participant)
        
        # Sync each event separately
        for event_name, participants in participants_by_event.items():
            try:
                event_worksheet = get_or_create_event_worksheet(spreadsheet, event_name)
                
                for participant in participants:
                    participant_row_data = [
                        registration.school_code,
                        registration.school_code,
                        registration.school_name,
                        registration.school_email,
                        registration.teacher_name,
                        registration.teacher_mobile,
                        participant.name,
                        participant.grade,
                        timezone.localtime(registration.created_at).strftime('%Y-%m-%d %H:%M:%S'),
                        timezone.localtime(registration.updated_at).strftime('%Y-%m-%d %H:%M:%S'),
                    ]
                    
                    def _sync_event_operation():
                        # Always append since we already removed old entries
                        event_worksheet.append_row(participant_row_data)
                    
                    try:
                        # Use retry with backoff for rate limiting
                        def _retry_sync_event():
                            return timeout_operation(_sync_event_operation)
                        retry_with_backoff(_retry_sync_event)
                        logger.debug(f"Successfully added participant {participant.name} to {event_name} sheet")
                    except SheetRateLimitError as e:
                        logger.error(f"Rate limit exceeded for participant {participant.name} to {event_name} sheet: {str(e)}")
                        # Continue with next participant instead of failing completely
                        continue
                    except SheetTimeoutError:
                        logger.error(f"Timeout while adding participant {participant.name} to {event_name} sheet")
                    except Exception as e:
                        logger.error(f"Failed to add participant {participant.name} to {event_name} sheet: {str(e)}")
                        
            except Exception as e:
                logger.error(f"Failed to sync event {event_name}: {str(e)}")
        
    except Exception as e:
        logger.error(f"Failed to sync registration {registration.school_code} to event sheets: {str(e)}", exc_info=True)


def sync_registration_to_sheets(registration):
    """
    Enhanced sync function that syncs to both main sheet and event sheets.
    This maintains backward compatibility while adding event-specific worksheets.
    """
    try:
        # Sync to main sheet (backward compatibility)
        sync_registration_to_main_sheet(registration)
        
        # Sync to event-specific sheets
        sync_registration_to_event_sheets(registration)
        
        logger.debug(f"Successfully completed enhanced sync for registration {registration.school_code}")
        
    except Exception as e:
        logger.error(f"Failed to sync registration {registration.school_code} with enhanced sync: {str(e)}", exc_info=True)


def delete_registration_from_sheets(registration):
    """Enhanced delete function that removes from both main sheet and event sheets."""
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            logger.warning("Google Sheets not configured, skipping delete")
            return
        
        # Delete from main sheet
        try:
            main_worksheet = spreadsheet.worksheet('Registrations')
            row_num = find_registration_row(main_worksheet, registration.school_code)
            
            if row_num:
                def _delete_main_operation():
                    main_worksheet.delete_rows(row_num)
                
                def _retry_delete_main():
                    return timeout_operation(_delete_main_operation)
                retry_with_backoff(_retry_delete_main, backoff_factor=1.5)  # Slightly shorter backoff for deletes
                logger.debug(f"Successfully deleted registration {registration.school_code} from main sheet")
            else:
                logger.debug(f"Registration {registration.school_code} not found in main sheet")
        except Exception as e:
            logger.error(f"Failed to delete registration {registration.school_code} from main sheet: {str(e)}")
        
        # Delete from event sheets
        try:
            # Use the same logic as remove_registration_from_event_sheets but for deletion
            worksheets = spreadsheet.worksheets()
            total_deleted = 0
            
            for worksheet in worksheets:
                worksheet_title = worksheet.title
                
                # Skip the main Registrations worksheet
                if worksheet_title == 'Registrations':
                    continue
                
                # This could be an event worksheet - try to delete participant rows
                try:
                    # Get all rows with the registration ID
                    all_values = worksheet.get_values()
                    rows_to_delete = []
                    
                    for row_num, row in enumerate(all_values, 1):
                        if len(row) > 0 and row[0] == registration.school_code:
                            rows_to_delete.append(row_num)
                    
                    # Delete rows in reverse order to maintain correct indices
                    deleted_from_worksheet = 0
                    for row_num in reversed(rows_to_delete):
                        try:
                            def _delete_event_operation():
                                worksheet.delete_rows(row_num)
                            
                            def _retry_delete_event():
                                return timeout_operation(_delete_event_operation)
                            retry_with_backoff(_retry_delete_event, backoff_factor=1.5)  # Slightly shorter backoff for deletes
                            deleted_from_worksheet += 1
                            total_deleted += 1
                            
                            # Add extra delay between delete operations to avoid rate limiting
                            if row_num != rows_to_delete[0]:  # Don't delay after the last delete
                                time.sleep(DELETE_REQUEST_INTERVAL)
                                
                        except Exception as e:
                            logger.error(f"Failed to delete row {row_num} from {worksheet_title}: {str(e)}")
                    
                    if deleted_from_worksheet > 0:
                        logger.debug(f"Successfully deleted {deleted_from_worksheet} rows for registration {registration.school_code} from {worksheet_title}")
                    elif len(rows_to_delete) > 0:
                        logger.warning(f"Found {len(rows_to_delete)} rows for registration {registration.school_code} in {worksheet_title} but failed to delete them")
                        
                except Exception as e:
                    logger.error(f"Failed to process worksheet {worksheet_title} for registration {registration.school_code}: {str(e)}")
            
            if total_deleted > 0:
                logger.debug(f"Successfully deleted total of {total_deleted} participant rows for registration {registration.school_code} from event sheets")
            else:
                logger.debug(f"No participant rows found for registration {registration.school_code} in event sheets")
        
        except Exception as e:
            logger.error(f"Failed to delete registration {registration.school_code} from event sheets: {str(e)}")
        
    except Exception as e:
        logger.error(f"Failed to delete registration {registration.school_code} from enhanced sheets: {str(e)}", exc_info=True)


def sync_all_registrations_to_event_sheets():
    """Sync all existing registrations to event sheets. Run this once to populate event sheets."""
    try:
        from api.models import Registration
        
        registrations = Registration.objects.all().prefetch_related('participants__event')
        total_registrations = registrations.count()
        
        logger.debug(f"Starting bulk sync of {total_registrations} registrations to event sheets")
        
        for i, registration in enumerate(registrations, 1):
            try:
                sync_registration_to_event_sheets(registration)
                if i % 10 == 0:  # Log progress every 10 registrations
                    logger.debug(f"Progress: {i}/{total_registrations} registrations synced to event sheets")
            except Exception as e:
                logger.error(f"Failed to sync registration {registration.school_code} during bulk sync: {str(e)}")
        
        logger.debug(f"Completed bulk sync of {total_registrations} registrations to event sheets")
        
    except Exception as e:
        logger.error(f"Failed to perform bulk sync to event sheets: {str(e)}", exc_info=True)


def clean_google_sheet():
    """Clean all data from Google Sheets while preserving worksheet structure and headers."""
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            logger.warning("Google Sheets not configured, skipping cleanup")
            return False
        
        logger.debug("Starting Google Sheet cleanup...")
        total_rows_deleted = 0
        worksheets_cleaned = 0
        
        # Get all worksheets
        worksheets = spreadsheet.worksheets()
        
        for worksheet in worksheets:
            try:
                worksheet_title = worksheet.title
                
                # Get all values to count data rows (excluding header)
                all_values = worksheet.get_values()
                
                if len(all_values) > 1:  # More than just header row
                    # Calculate how many data rows to delete
                    data_rows = len(all_values) - 1  # Subtract header row
                    
                    if data_rows > 0:
                        # Delete all data rows (starting from row 2, since row 1 is header)
                        def _clear_worksheet():
                            worksheet.delete_rows(2, data_rows)
                        
                        def _retry_clear():
                            return timeout_operation(_clear_worksheet)
                        retry_with_backoff(_retry_clear)
                        
                        total_rows_deleted += data_rows
                        worksheets_cleaned += 1
                        logger.debug(f"Cleaned {data_rows} rows from '{worksheet_title}' worksheet")
                else:
                    logger.debug(f"'{worksheet_title}' worksheet is already empty (header only)")
                    
            except Exception as e:
                logger.error(f"Failed to clean worksheet '{worksheet_title}': {str(e)}")
        
        logger.debug(f"Google Sheet cleanup completed: {total_rows_deleted} rows deleted from {worksheets_cleaned} worksheets")
        return True
        
    except Exception as e:
        logger.error(f"Failed to clean Google Sheet: {str(e)}", exc_info=True)
        return False


def verify_sheet_structure():
    """Verify that worksheet structure and headers are intact after cleanup."""
    try:
        spreadsheet = get_spreadsheet()
        if not spreadsheet:
            return False
        
        logger.debug("Verifying worksheet structure...")
        
        # Check main Registrations worksheet
        try:
            main_worksheet = spreadsheet.worksheet('Registrations')
            headers = main_worksheet.row_values(1)
            expected_headers = [
                'Registration ID', 'School Code', 'School Name', 'Teacher In-Charge Email',
                'Teacher Name', 'Teacher Mobile', 'Created At', 'Updated At',
                'Events', 'Participants with Grades'
            ]
            
            if headers != expected_headers:
                logger.warning(f"Registrations worksheet headers mismatch. Expected: {expected_headers}, Got: {headers}")
                return False
            else:
                logger.debug("✓ Registrations worksheet structure verified")
                
        except Exception as e:
            logger.error(f"Failed to verify Registrations worksheet: {str(e)}")
            return False
        
        # Check that we can create event worksheets (they will be created as needed)
        logger.debug("✓ Worksheet structure verification completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to verify sheet structure: {str(e)}", exc_info=True)
        return False
