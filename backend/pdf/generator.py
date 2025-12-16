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

        # Header
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="CODE 2K26 Registration Confirmation", ln=True, align='C')
        pdf.ln(10)

        # Registration ID
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt=f"Registration ID: {registration.registration_id}", ln=True, align='C')
        pdf.ln(10)

        # School Info
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="School Information", ln=True)
        pdf.set_font("Arial", size=12)
        pdf.cell(50, 8, txt="School Name:", ln=False)
        pdf.cell(150, 8, txt=registration.school_name, ln=True)
        pdf.cell(50, 8, txt="School Code:", ln=False)
        pdf.cell(150, 8, txt=registration.school_code, ln=True)
        pdf.cell(50, 8, txt="Email:", ln=False)
        pdf.cell(150, 8, txt=registration.school_email, ln=True)
        pdf.cell(50, 8, txt="Teacher Name:", ln=False)
        pdf.cell(150, 8, txt=registration.teacher_name, ln=True)
        pdf.cell(50, 8, txt="Teacher Mobile:", ln=False)
        pdf.cell(150, 8, txt=registration.teacher_mobile, ln=True)
        pdf.cell(50, 8, txt="Registered On:", ln=False)
        pdf.cell(150, 8, txt=registration.created_at.strftime('%Y-%m-%d %H:%M:%S'), ln=True)
        pdf.ln(5)

        # Events & Participants
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Registered Events & Participants", ln=True)
        pdf.set_font("Arial", size=12)
        for event_name, participants in events.items():
            pdf.cell(200, 8, txt=f"Event: {event_name}", ln=True)
            for participant in participants:
                pdf.cell(200, 8, txt=f"  - {participant}", ln=True)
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