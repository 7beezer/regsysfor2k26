import resend
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend
import logging

logger = logging.getLogger(__name__)

class ResendEmailBackend(BaseEmailBackend):
    """
    A custom Django email backend that uses Resend API.
    Enables Password Reset and other standard emails to work on Render.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        resend.api_key = getattr(settings, "RESEND_API_KEY", "")

    def send_messages(self, email_messages):
        if not email_messages:
            return 0
        
        count = 0
        for message in email_messages:
            try:
                params = {
                    "from": message.from_email or settings.DEFAULT_FROM_EMAIL,
                    "to": message.to,
                    "subject": message.subject,
                    "html": message.body if message.content_subtype == "html" else None,
                    "text": message.body if message.content_subtype != "html" else None,
                }
                
                # Handle multi-part (HTML + Text) messages
                if hasattr(message, 'alternatives') and message.alternatives:
                    for alt_content, alt_type in message.alternatives:
                        if alt_type == 'text/html':
                            params["html"] = alt_content
                
                resend.Emails.send(params)
                count += 1
            except Exception as e:
                logger.error(f"Resend backend failed to send email: {str(e)}")
                if not self.fail_silently:
                    raise
        return count
