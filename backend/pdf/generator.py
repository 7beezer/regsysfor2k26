"""
PDF generation service for registrations using FPDF with crash prevention.
Cross-platform compatible timeout implementation.
"""
from datetime import datetime
from django.http import FileResponse
from django.conf import settings
from pathlib import Path
import os
import logging
import threading
import time
from django.utils import timezone

logger = logging.getLogger(__name__)

# Set timeout for PDF generation (30 seconds)
PDF_GENERATION_TIMEOUT = 30


class PDFTimeoutError(Exception):
    """Exception raised when PDF generation times out."""
    pass


def timeout_operation(func, *args, **kwargs):
    """Execute a function with timeout protection (cross-platform)."""
    result = {'error': None, 'data': None}
    
    def worker():
        try:
            result['data'] = func(*args, **kwargs)
        except Exception as e:
            result['error'] = e
    
    thread = threading.Thread(target=worker)
    thread.daemon = True
    thread.start()
    thread.join(timeout=PDF_GENERATION_TIMEOUT)
    
    if thread.is_alive():
        raise PDFTimeoutError(f"Operation timed out after {PDF_GENERATION_TIMEOUT} seconds")
    
    if result['error']:
        raise result['error']
    
    return result['data']


def prepare_event_data(registration):
    """Prepare event data for PDF template with grades."""
    events = {}
    for participant in registration.participants.select_related('event').order_by('event__name', 'order').all():
        event_name = participant.event.name
        if event_name not in events:
            events[event_name] = []
        # Include grade with participant name
        participant_str = f"{participant.name} (Grade {participant.grade})"
        events[event_name].append(participant_str)
    return events


def generate_registration_pdf(registration):
    """
    Generate a PDF for a registration using FPDF.
    Saves to MEDIA_ROOT/pdfs and returns FileResponse.
    """
    events = prepare_event_data(registration)

    # Ensure pdf directory exists
    try:
        media_root = getattr(settings, 'MEDIA_ROOT', None) or getattr(settings, 'STATIC_ROOT', None) or Path(settings.BASE_DIR)
        pdf_dir = Path(media_root) / 'pdfs'
        pdf_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        logger.error(f"Failed to create PDF directory: {str(e)}")
        raise
    
    pdf_path = pdf_dir / f"CODE2K26_Registration_{registration.school_code}.pdf"
    file_handle = None

    try:
        # Use cross-platform timeout protection
        def _generate_pdf():
            try:
                from fpdf import FPDF
            except ImportError as e:
                logger.error("FPDF library not available")
                raise ImportError('FPDF library not installed') from e

            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            
            # Set margins to ensure content fits within page
            pdf.set_left_margin(10)
            pdf.set_right_margin(10)
            pdf.set_auto_page_break(True, margin=15)

            # Header
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(200, 10, txt="code2k26 Registration Info", ln=True, align='C')
            pdf.ln(10)

            # Registration ID
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(200, 10, txt=f"Registration ID: {registration.school_code}", ln=True, align='C')
            pdf.ln(10)

            # School Info with Grid Layout
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(200, 10, txt="School Information", ln=True)
            pdf.set_font("Arial", size=12)
            
            # Create a grid-like layout for school information
            # Column widths: 50 for labels, 130 for values (total 180, leaving 20mm margin)
            col_width_label = 50
            col_width_value = 130
            row_height = 8
            
            # Draw grid headers
            pdf.set_fill_color(200, 200, 200)
            pdf.cell(col_width_label, row_height, txt="Field", border=1, fill=True)
            pdf.cell(col_width_value, row_height, txt="Value", border=1, fill=True, ln=True)
            
            # Reset fill color
            pdf.set_fill_color(255, 255, 255)
            
            # Truncate long text to prevent overflow
            school_name = registration.school_name[:40] if len(registration.school_name) > 40 else registration.school_name
            school_code = registration.school_code[:20] if len(registration.school_code) > 20 else registration.school_code
            school_email = registration.school_email[:40] if len(registration.school_email) > 40 else registration.school_email
            teacher_name = registration.teacher_name[:40] if len(registration.teacher_name) > 40 else registration.teacher_name
            teacher_mobile = registration.teacher_mobile[:20] if len(registration.teacher_mobile) > 20 else registration.teacher_mobile
            
            # School Name
            pdf.cell(col_width_label, row_height, txt="School Name:", border=1)
            pdf.cell(col_width_value, row_height, txt=school_name, border=1, ln=True)
            
            # School Code
            pdf.cell(col_width_label, row_height, txt="School Code:", border=1)
            pdf.cell(col_width_value, row_height, txt=school_code, border=1, ln=True)
            
            # Email
            pdf.cell(col_width_label, row_height, txt="Email:", border=1)
            pdf.cell(col_width_value, row_height, txt=school_email, border=1, ln=True)
            
            # Teacher Name
            pdf.cell(col_width_label, row_height, txt="Teacher Name:", border=1)
            pdf.cell(col_width_value, row_height, txt=teacher_name, border=1, ln=True)
            
            # Teacher Mobile
            pdf.cell(col_width_label, row_height, txt="Teacher Mobile:", border=1)
            pdf.cell(col_width_value, row_height, txt=teacher_mobile, border=1, ln=True)
            
            # Registered On
            pdf.cell(col_width_label, row_height, txt="Registered On:", border=1)
            pdf.cell(col_width_value, row_height, txt=timezone.localtime(registration.created_at).strftime('%Y-%m-%d %H:%M:%S'), border=1, ln=True)
            
            pdf.ln(10)

            # Events & Participants with Grid Layout
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(200, 10, txt="Registered Events & Participants", ln=True)
            pdf.set_font("Arial", size=12)
            
            # Create a grid for events and participants
            col_width_event = 90
            col_width_participant = 90
            row_height = 8
            
            # Function to draw table headers
            def draw_event_headers():
                pdf.set_fill_color(200, 200, 200)
                pdf.cell(col_width_event, row_height, txt="Event Name", border=1, fill=True)
                pdf.cell(col_width_participant, row_height, txt="Participants", border=1, fill=True, ln=True)
                pdf.set_fill_color(255, 255, 255)
            
            # Draw initial headers
            draw_event_headers()
            
            # Populate grid with event data
            for event_name, participants_list in events.items():
                num_participants = len(participants_list)
                
                # Calculate total height for this event
                total_height = num_participants * row_height
                
                # Check if event fits on current page (leave 20mm margin for footer)
                page_height = 297  # A4 height in mm
                bottom_margin = 20
                current_y = pdf.get_y()
                
                if current_y + total_height > page_height - bottom_margin:
                    # Event doesn't fit, start new page
                    pdf.add_page()
                    pdf.set_font("Arial", size=12)
                    draw_event_headers()
                
                # Draw event name cell with rowspan effect
                x_start = pdf.get_x()
                y_start = pdf.get_y()
                
                # Truncate event name if too long
                event_name_truncated = event_name[:30] if len(event_name) > 30 else event_name
                
                # Draw the event name cell (single cell spanning multiple rows)
                pdf.cell(col_width_event, total_height, txt=event_name_truncated, border=1, align='C')
                
                # Now draw participant cells
                for i, participant_name in enumerate(participants_list):
                    # Set position for each participant row
                    pdf.set_xy(x_start + col_width_event, y_start + (i * row_height))
                    # Truncate participant name if too long
                    participant_name_truncated = participant_name[:25] if len(participant_name) > 25 else participant_name
                    pdf.cell(col_width_participant, row_height, txt=participant_name_truncated, border=1)
                
                # Move to next event (new row)
                pdf.set_xy(x_start, y_start + total_height)
            
            pdf.ln(10)

            # Footer
            pdf.set_font("Arial", size=10)
            pdf.cell(200, 10, txt=f"Generated on {timezone.localtime(timezone.now()).strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align='C')

            # Output to file with proper error handling
            try:
                pdf.output(str(pdf_path))
            except Exception as e:
                logger.error(f"Failed to write PDF file: {str(e)}")
                raise

            # Return FileResponse with proper file handling
            try:
                file_handle = open(pdf_path, 'rb')
                response = FileResponse(file_handle, content_type='application/pdf')
                filename = f"CODE2K26_Registration_{registration.school_code}.pdf"
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                return response
            except Exception as e:
                logger.error(f"Failed to create FileResponse: {str(e)}")
                raise
        
        return timeout_operation(_generate_pdf)

    except PDFTimeoutError:
        logger.error(f"PDF generation timed out for registration {registration.school_code}")
        raise
    except Exception as e:
        logger.error(f"Failed to generate PDF for registration {registration.school_code}: {str(e)}", exc_info=True)
        raise
    finally:
        # Ensure file handle is closed if there was an error
        if file_handle and not file_handle.closed:
            try:
                file_handle.close()
            except:
                pass


def ensure_registration_pdf(registration):
    """Ensure a PDF exists for `registration`. Generates and saves the file if missing.

    This function intentionally discards the HttpResponse and only performs generation side-effects.
    It's safe to call from a background thread.
    """
    try:
        # Call the main generator which writes file; ignore the returned response
        generate_registration_pdf(registration)
    except Exception as e:
        logger.error(f"Pre-generate PDF failed for {registration.school_code}: {str(e)}", exc_info=True)


def generate_event_participants_pdf(event):
    """
    Generate a PDF for all participants in an event using FPDF.
    Saves to MEDIA_ROOT/pdfs and returns FileResponse.
    """
    # Get all participants for this event
    participants = event.participants.select_related('registration').order_by(
        'registration__school_name', 'order'
    )
    
    # Ensure pdf directory exists
    try:
        media_root = getattr(settings, 'MEDIA_ROOT', None) or getattr(settings, 'STATIC_ROOT', None) or Path(settings.BASE_DIR)
        pdf_dir = Path(media_root) / 'pdfs'
        pdf_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        logger.error(f"Failed to create PDF directory: {str(e)}")
        raise
    
    pdf_path = pdf_dir / f"CODE2K26_Event_{event.code}_Participants.pdf"
    file_handle = None

    try:
        # Use cross-platform timeout protection
        def _generate_event_pdf():
            try:
                from fpdf import FPDF
            except ImportError as e:
                logger.error("FPDF library not available")
                raise ImportError('FPDF library not installed') from e

            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            
            # Set margins to ensure content fits within page
            pdf.set_left_margin(10)
            pdf.set_right_margin(10)
            pdf.set_auto_page_break(True, margin=15)

            # Header
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(200, 10, txt=f"{event.name} - Participant List", ln=True, align='C')
            pdf.ln(10)

            # Event Information
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(200, 10, txt="Event Information", ln=True)
            pdf.set_font("Arial", size=12)
            
            # Create a grid-like layout for event information
            col_width_label = 50
            col_width_value = 130
            row_height = 8
            
            # Draw grid headers
            pdf.set_fill_color(200, 200, 200)
            pdf.cell(col_width_label, row_height, txt="Field", border=1, fill=True)
            pdf.cell(col_width_value, row_height, txt="Value", border=1, fill=True, ln=True)
            
            # Reset fill color
            pdf.set_fill_color(255, 255, 255)
            
            # Event Name
            pdf.cell(col_width_label, row_height, txt="Event Name:", border=1)
            event_name_truncated = event.name[:40] if len(event.name) > 40 else event.name
            pdf.cell(col_width_value, row_height, txt=event_name_truncated, border=1, ln=True)
            
            # Event Code
            pdf.cell(col_width_label, row_height, txt="Event Code:", border=1)
            event_code_truncated = event.code[:20] if len(event.code) > 20 else event.code
            pdf.cell(col_width_value, row_height, txt=event_code_truncated, border=1, ln=True)
            
            # Grade Range
            pdf.cell(col_width_label, row_height, txt="Grade Range:", border=1)
            pdf.cell(col_width_value, row_height, txt=f"Grade {event.grade_min} - {event.grade_max}", border=1, ln=True)
            
            # Max Participants
            pdf.cell(col_width_label, row_height, txt="Max Per School:", border=1)
            pdf.cell(col_width_value, row_height, txt=str(event.max_participants), border=1, ln=True)
            
            # Total Participants
            pdf.cell(col_width_label, row_height, txt="Total Participants:", border=1)
            pdf.cell(col_width_value, row_height, txt=str(participants.count()), border=1, ln=True)
            
            pdf.ln(10)

            # Participants List with Grid Layout
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(200, 10, txt="Participants List", ln=True)
            pdf.set_font("Arial", size=12)
            
            # Create a grid for participants
            col_width_school = 60
            col_width_participant = 50
            col_width_grade = 30
            col_width_teacher = 40
            row_height = 8
            
            # Draw grid headers
            pdf.set_fill_color(200, 200, 200)
            pdf.cell(col_width_school, row_height, txt="School Name", border=1, fill=True)
            pdf.cell(col_width_participant, row_height, txt="Participant", border=1, fill=True)
            pdf.cell(col_width_grade, row_height, txt="Grade", border=1, fill=True)
            pdf.cell(col_width_teacher, row_height, txt="Teacher", border=1, fill=True, ln=True)
            
            # Reset fill color
            pdf.set_fill_color(255, 255, 255)
            
            # Populate grid with participant data
            for participant in participants:
                # School name
                school_name = participant.registration.school_name[:25] if len(participant.registration.school_name) > 25 else participant.registration.school_name
                pdf.cell(col_width_school, row_height, txt=school_name, border=1)
                
                # Participant name and grade
                participant_name = participant.name[:20] if len(participant.name) > 20 else participant.name
                pdf.cell(col_width_participant, row_height, txt=participant_name, border=1)
                
                # Grade
                pdf.cell(col_width_grade, row_height, txt=str(participant.grade), border=1, align='C')
                
                # Teacher name
                teacher_name = participant.registration.teacher_name[:15] if len(participant.registration.teacher_name) > 15 else participant.registration.teacher_name
                pdf.cell(col_width_teacher, row_height, txt=teacher_name, border=1, ln=True)
            
            pdf.ln(10)

            # Footer
            pdf.set_font("Arial", size=10)
            pdf.cell(200, 10, txt=f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align='C')
            pdf.cell(200, 5, txt=f"Total Participants: {participants.count()}", ln=True, align='C')

            # Output to file
            try:
                pdf.output(str(pdf_path))
            except Exception as e:
                logger.error(f"Failed to write PDF file: {str(e)}")
                raise

            # Return FileResponse
            try:
                file_handle = open(pdf_path, 'rb')
                response = FileResponse(file_handle, content_type='application/pdf')
                filename = f"CODE2K26_Event_{event.code}_Participants.pdf"
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                return response
            except Exception as e:
                logger.error(f"Failed to create FileResponse: {str(e)}")
                raise
        
        return timeout_operation(_generate_event_pdf)

    except PDFTimeoutError:
        logger.error(f"PDF generation timed out for event {event.name}")
        raise
    except Exception as e:
        logger.error(f"Failed to generate PDF for event {event.name}: {str(e)}", exc_info=True)
        raise
    finally:
        # Ensure file handle is closed if there was an error
        if file_handle and not file_handle.closed:
            try:
                file_handle.close()
            except:
                pass