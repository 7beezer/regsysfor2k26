"""
Email service for sending registration emails.
"""
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings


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
    """Send registration confirmation email."""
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
    
    html_message = render_to_string('registration_email.html', context)
    subject = f'Registration Completed 🎉 - CODE 2K26'
    
    send_mail(
        subject=subject,
        message='',  # Plain text version (empty, HTML only)
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[registration.school_email],
        html_message=html_message,
        fail_silently=False,
    )


def send_registration_update_email(registration):
    """Send registration update email."""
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
    
    html_message = render_to_string('registration_update_email.html', context)
    subject = f'Registration Updated 🎉 - CODE 2K26'
    
    send_mail(
        subject=subject,
        message='',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[registration.school_email],
        html_message=html_message,
        fail_silently=False,
    )


