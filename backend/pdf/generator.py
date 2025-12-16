"""
PDF generation service for registrations using FPDF.
"""
from datetime import datetime
from django.http import FileResponse
from django.conf import settings
from pathlib import Path
import os


def prepare_event_data(registration):
    """Prepare event data for PDF template."""
    events = {}
    for participant in registration.participants.select_related('event').order_by('event__name', 'order').all():
        event_name = participant.event.name
        if event_name not in events:
            events[event_name] = []
        events[event_name].append(participant.name)
    return events


def generate_registration_pdf(registration):
    """
    Generate a PDF for a registration using FPDF.
    Saves to MEDIA_ROOT/pdfs and returns FileResponse.
    """
    events = prepare_event_data(registration)

    # Ensure pdf directory exists
    media_root = getattr(settings, 'MEDIA_ROOT', None) or getattr(settings, 'STATIC_ROOT', None) or Path(settings.BASE_DIR)
    pdf_dir = Path(media_root) / 'pdfs'
    os.makedirs(pdf_dir, exist_ok=True)
    pdf_path = pdf_dir / f"CODE2K26_Registration_{registration.registration_id}.pdf"

    try:
        from fpdf import FPDF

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
        pdf.cell(200, 10, txt=f"Registration ID: {registration.registration_id}", ln=True, align='C')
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
        
        # School Name
        pdf.cell(col_width_label, row_height, txt="School Name:", border=1)
        pdf.cell(col_width_value, row_height, txt=registration.school_name, border=1, ln=True)
        
        # School Code
        pdf.cell(col_width_label, row_height, txt="School Code:", border=1)
        pdf.cell(col_width_value, row_height, txt=registration.school_code, border=1, ln=True)
        
        # Email
        pdf.cell(col_width_label, row_height, txt="Email:", border=1)
        pdf.cell(col_width_value, row_height, txt=registration.school_email, border=1, ln=True)
        
        # Teacher Name
        pdf.cell(col_width_label, row_height, txt="Teacher Name:", border=1)
        pdf.cell(col_width_value, row_height, txt=registration.teacher_name, border=1, ln=True)
        
        # Teacher Mobile
        pdf.cell(col_width_label, row_height, txt="Teacher Mobile:", border=1)
        pdf.cell(col_width_value, row_height, txt=registration.teacher_mobile, border=1, ln=True)
        
        # Registered On
        pdf.cell(col_width_label, row_height, txt="Registered On:", border=1)
        pdf.cell(col_width_value, row_height, txt=registration.created_at.strftime('%Y-%m-%d %H:%M:%S'), border=1, ln=True)
        
        pdf.ln(10)

        # Events & Participants with Grid Layout
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Registered Events & Participants", ln=True)
        pdf.set_font("Arial", size=12)
        
        # Create a grid for events and participants
        col_width_event = 90
        col_width_participant = 90
        row_height = 8
        
        # Draw grid headers
        pdf.set_fill_color(200, 200, 200)
        pdf.cell(col_width_event, row_height, txt="Event Name", border=1, fill=True)
        pdf.cell(col_width_participant, row_height, txt="Participants", border=1, fill=True, ln=True)
        
        # Reset fill color
        pdf.set_fill_color(255, 255, 255)
        
        # Populate grid with event data
        for event_name, participants in events.items():
            # Event name cell
            pdf.cell(col_width_event, row_height, txt=event_name, border=1)
            
            # Participants cell (comma-separated)
            participants_text = ", ".join(participants)
            pdf.cell(col_width_participant, row_height, txt=participants_text, border=1, ln=True)
        
        pdf.ln(10)

        # Footer
        pdf.set_font("Arial", size=10)
        pdf.cell(200, 10, txt=f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align='C')

        # Output to file
        pdf.output(str(pdf_path))

        # Return FileResponse
        f = open(pdf_path, 'rb')
        response = FileResponse(f, content_type='application/pdf')
        filename = f"CODE2K26_Registration_{registration.registration_id}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to generate PDF for registration {registration.registration_id}: {str(e)}", exc_info=True)
        raise ImportError('FPDF generation failed') from e


def ensure_registration_pdf(registration):
    """Ensure a PDF exists for `registration`. Generates and saves the file if missing.

    This function intentionally discards the HttpResponse and only performs generation side-effects.
    It's safe to call from a background thread.
    """
    try:
        # Call the main generator which writes file; ignore the returned response
        generate_registration_pdf(registration)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Pre-generate PDF failed for {registration.registration_id}: {e}", exc_info=True)