"""
Sync registration data to Google Sheets.
"""
from django.conf import settings
from .client import get_spreadsheet


def get_or_create_worksheet(spreadsheet, worksheet_name='Registrations'):
    """Get or create the worksheet."""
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


def format_participants(registration):
    """Format participants data for spreadsheet with grades."""
    events_data = {}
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


def find_registration_row(worksheet, registration_id):
    """Find the row number for a registration ID."""
    try:
        cell = worksheet.find(registration_id)
        return cell.row
    except Exception:
        return None


def sync_registration_to_sheets(registration):
    """
    Sync a registration to Google Sheets.
    Creates a new row or updates existing row.
    """
    spreadsheet = get_spreadsheet()
    if not spreadsheet:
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
    
    if row_num:
        # Update existing row (skip header row)
        worksheet.update(f'A{row_num}:J{row_num}', [row_data])
    else:
        # Append new row
        worksheet.append_row(row_data)


def delete_registration_from_sheets(registration):
    """Delete a registration from Google Sheets."""
    spreadsheet = get_spreadsheet()
    if not spreadsheet:
        return
    
    try:
        worksheet = spreadsheet.worksheet('Registrations')
        row_num = find_registration_row(worksheet, registration.registration_id)
        
        if row_num:
            worksheet.delete_rows(row_num)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to delete registration from Sheets: {str(e)}")


