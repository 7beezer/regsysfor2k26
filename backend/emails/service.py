"""
Email service for sending registration emails with improved error handling.
"""
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def prepare_event_data(registration):
    """Prepare event data for email template with grades."""
    events = {}
    for participant in registration.participants.select_related('event').all():
        event_name = participant.event.name
        if event_name not in events:
            events[event_name] = []
        # Include grade with participant name
        participant_str = f"{participant.name} (Grade {participant.grade})"
        events[event_name].append(participant_str)
    return events


def send_registration_email(registration):
    """Send registration confirmation email with error handling."""
    try:
        events = prepare_event_data(registration)
        
        context = {
            'registration_id': registration.registration_id,
            'school_code': registration.school_code,
            'school_name': registration.school_name,
            'teacher_in_charge_email': registration.school_email,
            'teacher_name': registration.teacher_name,
            'teacher_mobile': registration.teacher_mobile,
            'events': events,
        }
        
        try:
            html_message = render_to_string('registration_email.html', context)
        except Exception as e:
            logger.error(f"Failed to render registration email template: {str(e)}")
            # Fallback to simple message
            html_message = f"""
            <html>
            <body>
                <h1>Registration Completed - CODE 2K26</h1>
                <p>Thank you for registering for CODE 2K26!</p>
                <p><strong>Registration ID:</strong> {registration.registration_id}</p>
                <p><strong>School Code:</strong> {registration.school_code}</p>
                <p><strong>School Name:</strong> {registration.school_name}</p>
                <p>You will receive further details soon.</p>
            </body>
            </html>
            """
        
        subject = f'Registration Completed 🎉 - CODE 2K26'
        
        # Validate email settings
        if not settings.DEFAULT_FROM_EMAIL:
            logger.error("DEFAULT_FROM_EMAIL is not configured")
            return
            
        if not registration.school_email:
            logger.error(f"No school email for registration {registration.registration_id}")
            return
            
        send_mail(
            subject=subject,
            message='',  # Plain text version (empty, HTML only)
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[registration.school_email],
            html_message=html_message,
            fail_silently=True,  # Don't crash if email fails
        )
        
        logger.info(f"Registration email sent successfully for {registration.registration_id}")
        
    except Exception as e:
        logger.error(f"Failed to send registration email for {registration.registration_id}: {str(e)}", exc_info=True)


def send_registration_update_email(registration):
    """Send registration update email with error handling."""
    try:
        events = prepare_event_data(registration)
        
        context = {
            'registration_id': registration.registration_id,
            'school_code': registration.school_code,
            'school_name': registration.school_name,
            'teacher_in_charge_email': registration.school_email,
            'teacher_name': registration.teacher_name,
            'teacher_mobile': registration.teacher_mobile,
            'events': events,
        }
        
        try:
            html_message = render_to_string('registration_update_email.html', context)
        except Exception as e:
            logger.error(f"Failed to render registration update email template: {str(e)}")
            # Fallback to simple message
            html_message = f"""
            <html>
            <body>
                <h1>Registration Updated - CODE 2K26</h1>
                <p>Your registration has been updated!</p>
                <p><strong>Registration ID:</strong> {registration.registration_id}</p>
                <p><strong>School Code:</strong> {registration.school_code}</p>
                <p><strong>School Name:</strong> {registration.school_name}</p>
                <p>If you have any questions, please contact us.</p>
            </body>
            </html>
            """
        
        subject = f'Registration Updated 🎉 - CODE 2K26'
        
        # Validate email settings
        if not settings.DEFAULT_FROM_EMAIL:
            logger.error("DEFAULT_FROM_EMAIL is not configured")
            return
            
        if not registration.school_email:
            logger.error(f"No school email for registration {registration.registration_id}")
            return
            
        send_mail(
            subject=subject,
            message='',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[registration.school_email],
            html_message=html_message,
            fail_silently=True,  # Don't crash if email fails
        )
        
        logger.info(f"Registration update email sent successfully for {registration.registration_id}")
        
    except Exception as e:
        logger.error(f"Failed to send registration update email for {registration.registration_id}: {str(e)}", exc_info=True)
