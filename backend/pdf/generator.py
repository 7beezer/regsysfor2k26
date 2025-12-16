"""
PDF generation service for registrations.
"""
from datetime import datetime
from django.template.loader import render_to_string
from django.http import HttpResponse
from io import BytesIO
from django.http import HttpResponse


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
    Generate a PDF for a registration.
    Returns HttpResponse with PDF content.
    """
    events = prepare_event_data(registration)

    context = {
        'registration_id': registration.registration_id,
        'school_code': registration.school_code,
        'school_name': registration.school_name,
        'teacher_in_charge_email': registration.school_email,
        'teacher_name': registration.teacher_name,
        'teacher_mobile': registration.teacher_mobile,
        'created_at': registration.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'events': events,
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }

    # Try WeasyPrint first (preferred HTML -> PDF)
    try:
        from weasyprint import HTML

        html_string = render_to_string('pdf_template.html', context)
        html = HTML(string=html_string)
        pdf_file = html.write_pdf()
        response = HttpResponse(pdf_file, content_type='application/pdf')
        filename = f"CODE2K26_Registration_{registration.registration_id}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    except Exception:
        # Fall back to ReportLab-based simple PDF if WeasyPrint unavailable
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
        except Exception as e:
            # ReportLab not available either
            raise ImportError('No PDF backend available (WeasyPrint and ReportLab missing)') from e

        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        x_margin = 40
        y = height - 60

        c.setFont('Helvetica-Bold', 14)
        c.drawString(x_margin, y, 'CODE2K26 Registration')
        y -= 24

        c.setFont('Helvetica', 11)
        c.drawString(x_margin, y, f'Registration ID: {registration.registration_id}')
        y -= 18
        c.drawString(x_margin, y, f'School Code: {registration.school_code}')
        y -= 18
        c.drawString(x_margin, y, f'School Name: {registration.school_name}')
        y -= 18
        c.drawString(x_margin, y, f'Teacher In-Charge Email: {registration.school_email}')
        y -= 18
        c.drawString(x_margin, y, f'Teacher: {registration.teacher_name} ({registration.teacher_mobile})')
        y -= 26

        c.setFont('Helvetica-Bold', 12)
        c.drawString(x_margin, y, 'Events & Participants:')
        y -= 18

        c.setFont('Helvetica', 10)
        for event_name, names in events.items():
            c.drawString(x_margin + 8, y, f'- {event_name}')
            y -= 16
            for pname in names:
                c.drawString(x_margin + 18, y, f'• {pname}')
                y -= 14
                if y < 80:
                    c.showPage()
                    y = height - 60
                    c.setFont('Helvetica', 10)

        c.showPage()
        c.save()
        pdf_value = buffer.getvalue()
        buffer.close()

        response = HttpResponse(pdf_value, content_type='application/pdf')
        filename = f"CODE2K26_Registration_{registration.registration_id}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

