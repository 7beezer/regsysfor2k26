"""
API views for CODE2K26 Registration System (JWT-authenticated).
"""
from django.conf import settings
from django.db import models as dj_models
from rest_framework import generics, viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Event, Registration, Participant
from .serializers import (
    EventSerializer, RegistrationSerializer,
    RegistrationUpdateSerializer, SignUpSerializer
)
from .permissions import AdminOnly
from .throttles import LoginThrottle, SignUpThrottle
from sheets.enhanced_sync import sync_registration_to_sheets as enhanced_sync_registration_to_sheets
from sheets.sync import delete_registration_from_sheets
from emails.service import send_registration_email, send_registration_update_email
from django.db import transaction
import threading
import logging

logger = logging.getLogger(__name__)


class SignUpView(generics.CreateAPIView):
    """Create a new school account (User + Registration)."""
    permission_classes = [AllowAny]
    serializer_class = SignUpSerializer

    def perform_create(self, serializer):
        registration = serializer.save()
        
        # Trigger background tasks for new registration
        def _bg_tasks():
            try:
                enhanced_sync_registration_to_sheets(registration)
                send_registration_email(registration)
            except Exception as e:
                logger.error(f"Sign-up background tasks failed: {str(e)}")
        
        threading.Thread(target=_bg_tasks).start()
        return registration

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        registration = serializer.save()

        # Sync to Google Sheets (non-blocking)
        def _sync_sheets():
            try:
                enhanced_sync_registration_to_sheets(registration)
            except Exception as e:
                logger.error(f"Failed to sync registration {registration.school_code} to Sheets: {str(e)}")
        threading.Thread(target=_sync_sheets).start()

        # Send email (non-blocking)
        def _send_email():
            try:
                send_registration_email(registration)
            except Exception as e:
                logger.error(f"Failed to send email for registration {registration.school_code}: {str(e)}")
        threading.Thread(target=_send_email).start()

        return Response(
            {'school_code': registration.school_code, 'message': 'Registration successful'},
            status=status.HTTP_201_CREATED
        )


class EventViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing events."""
    queryset = Event.objects.filter(is_active=True)
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    pagination_class = None  # Disable pagination — frontend expects a plain array


class RegistrationViewSet(viewsets.ViewSet):
    """Authenticated school registration management."""
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """GET /api/registration/ — return current user's registration."""
        try:
            registration = request.user.registration
        except Registration.DoesNotExist:
            return Response({'error': 'No registration found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = RegistrationSerializer(registration)
        return Response(serializer.data)

    def create(self, request):
        """POST /api/registration/ — update current user's registration."""
        try:
            registration = request.user.registration
        except Registration.DoesNotExist:
            return Response({'error': 'No registration found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = RegistrationUpdateSerializer(registration, data=request.data)
        serializer.is_valid(raise_exception=True)
        registration = serializer.save()

        # Sync to Google Sheets (non-blocking)
        def _sync_sheets():
            try:
                enhanced_sync_registration_to_sheets(registration)
            except Exception as e:
                logger.error(f"Failed to sync registration {registration.school_code} to Sheets: {str(e)}")
        threading.Thread(target=_sync_sheets).start()

        # No more update emails per request
        pass
        # def _send_update():
        #     try:
        #         send_registration_update_email(registration)
        #     except Exception as e:
        #         logger.error(f"Failed to send update email for registration {registration.school_code}: {str(e)}")
        # threading.Thread(target=_send_update).start()

        response_serializer = RegistrationSerializer(registration)
        return Response(response_serializer.data)

    def destroy(self, request, *args, **kwargs):
        """DELETE /api/registration/ — delete current user's registration + account."""
        try:
            registration = request.user.registration
        except Registration.DoesNotExist:
            return Response({'error': 'No registration found'}, status=status.HTTP_404_NOT_FOUND)

        # Capture data before deletion
        reg_data = {
            'school_code': registration.school_code,
            'school_email': registration.school_email,
            'school_name': registration.school_name,
        }

        # Delete the user (CASCADE removes registration)
        request.user.delete()

        # Background cleanup for Google Sheets
        def _cleanup():
            try:
                temp = type('Temp', (), {
                    'school_code': reg_data['school_code'],
                    'school_email': reg_data['school_email'],
                    'school_name': reg_data['school_name'],
                })()
                delete_registration_from_sheets(temp)
            except Exception as e:
                logger.error(f"Failed to cleanup sheets for {reg_data['school_code']}: {str(e)}")

        threading.Thread(target=_cleanup).start()

        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([AllowAny])
def admin_login(request):
    """Simple password-based admin login."""
    # Use login throttle to prevent brute force
    throttle = LoginThrottle()
    if not throttle.allow_request(request, admin_login):
        return Response(
            {'error': 'Too many login attempts. Please wait.'},
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )

    password = request.data.get('password')

    if password == settings.ADMIN_PASSWORD:
        return Response({'success': True, 'message': 'Login successful'})

    return Response(
        {'success': False, 'error': 'Invalid password'},
        status=status.HTTP_401_UNAUTHORIZED
    )


@api_view(['GET'])
@permission_classes([AdminOnly])
def admin_registrations(request):
    """List all registrations for admin with search and pagination."""
    search_query = request.query_params.get('search', '')
    queryset = Registration.objects.prefetch_related('participants__event').all()

    if search_query:
        queryset = queryset.filter(
            dj_models.Q(school_code__icontains=search_query) |
            dj_models.Q(school_name__icontains=search_query) |
            dj_models.Q(school_email__icontains=search_query)
        )

    from rest_framework.pagination import PageNumberPagination
    paginator = PageNumberPagination()
    paginator.page_size = 50
    page = paginator.paginate_queryset(queryset, request)

    if page is not None:
        serializer = RegistrationSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    serializer = RegistrationSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AdminOnly])
def admin_events_with_counts(request):
    """Get all events with participant counts."""
    events = Event.objects.filter(is_active=True).annotate(
        participant_count=dj_models.Count('participants')
    ).order_by('name')

    events_data = []
    for event in events:
        events_data.append({
            'id': event.id,
            'name': event.name,
            'code': event.code,
            'max_participants': event.max_participants,
            'grade_min': event.grade_min,
            'grade_max': event.grade_max,
            'participant_count': event.participant_count,
            'created_at': event.created_at,
        })

    return Response(events_data)


@api_view(['GET'])
@permission_classes([AdminOnly])
def admin_event_participants(request, event_id):
    """Get all participants for a specific event."""
    try:
        event = Event.objects.get(id=event_id, is_active=True)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)

    participants = Participant.objects.filter(
        event=event
    ).select_related('registration').order_by(
        'registration__school_name', 'order'
    )

    participants_data = []
    for participant in participants:
        participants_data.append({
            'id': participant.id,
            'name': participant.name,
            'grade': participant.grade,
            'order': participant.order,
            'registration': {
                'id': participant.registration.id,
                'school_code': participant.registration.school_code,
                'school_name': participant.registration.school_name,
                'school_email': participant.registration.school_email,
                'teacher_name': participant.registration.teacher_name,
                'teacher_mobile': participant.registration.teacher_mobile,
            }
        })

    return Response({
        'event': {
            'id': event.id,
            'name': event.name,
            'code': event.code,
            'max_participants': event.max_participants,
            'grade_min': event.grade_min,
            'grade_max': event.grade_max,
        },
        'participants': participants_data,
        'total_participants': len(participants_data)
    })


@api_view(['GET'])
@permission_classes([AdminOnly])
def admin_registration_pdf(request, school_id):
    """Generate and download PDF for a registration."""
    try:
        registration = Registration.objects.prefetch_related('participants__event').get(id=school_id)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found'}, status=status.HTTP_404_NOT_FOUND)

    try:
        from pdf.generator import generate_registration_pdf
        pdf_response = generate_registration_pdf(registration)
        return pdf_response
    except Exception as e:
        logger.error(f"Failed to generate PDF for registration {registration.school_code}: {str(e)}", exc_info=True)
        return Response(
            {'error': f'Failed to generate PDF: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AdminOnly])
def admin_event_pdf(request, event_id):
    """Generate and download PDF for all participants in an event."""
    try:
        event = Event.objects.get(id=event_id, is_active=True)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)

    try:
        from pdf.generator import generate_event_participants_pdf
        pdf_response = generate_event_participants_pdf(event)
        return pdf_response
    except Exception as e:
        logger.error(f"Failed to generate PDF for event {event.name}: {str(e)}", exc_info=True)
        return Response(
            {'error': f'Failed to generate PDF: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([AdminOnly])
def admin_delete_registration(request, school_id):
    """Admin: delete a registration and its linked user account."""
    try:
        registration = Registration.objects.get(id=school_id)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found'}, status=status.HTTP_404_NOT_FOUND)

    reg_data = {
        'school_code': registration.school_code,
        'school_email': registration.school_email,
        'school_name': registration.school_name,
    }

    # Delete the user (CASCADE removes registration + participants)
    registration.user.delete()

    # Background cleanup for Google Sheets
    def _cleanup():
        try:
            temp = type('Temp', (), reg_data)()
            delete_registration_from_sheets(temp)
        except Exception as e:
            logger.error(f"Failed to cleanup sheets for {reg_data['school_code']}: {str(e)}")

    t = threading.Thread(target=_cleanup, daemon=True)
    t.start()

    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'PUT'])
@permission_classes([AdminOnly])
def admin_edit_registration(request, school_id):
    """Admin: get or update a specific registration."""
    try:
        registration = Registration.objects.prefetch_related('participants__event').get(id=school_id)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = RegistrationSerializer(registration)
        return Response(serializer.data)

    # PUT: update
    from .serializers import RegistrationUpdateSerializer
    serializer = RegistrationUpdateSerializer(registration, data=request.data)
    serializer.is_valid(raise_exception=True)
    registration = serializer.save()

    # Sync to sheets in background
    try:
        enhanced_sync_registration_to_sheets(registration)
    except Exception as e:
        logger.error(f"Failed to sync registration {registration.school_code} to Sheets: {str(e)}")

    response_serializer = RegistrationSerializer(registration)
    return Response(response_serializer.data)


# ---- PASSWORD RESET ----

@api_view(['POST'])
@permission_classes([AllowAny])
def request_password_reset(request):
    """Send a password reset email with a token link."""
    from django.contrib.auth.models import User
    from django.contrib.auth.tokens import default_token_generator
    from django.utils.http import urlsafe_base64_encode
    from django.utils.encoding import force_bytes
    from django.core.mail import send_mail

    email = request.data.get('email', '').strip().lower()
    if not email:
        return Response({'error': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)

    # Always return success to prevent email enumeration
    try:
        user = User.objects.get(username=email)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        frontend_url = settings.FRONTEND_URL.rstrip('/')
        reset_link = f"{frontend_url}/reset-password/{uid}/{token}"

        def _send_reset_email():
            try:
                from django.template.loader import render_to_string
                html_message = render_to_string('password_reset_email.html', {'reset_link': reset_link})
                
                send_mail(
                    subject='code2k26 — Reset Your Password',
                    message=f'Click the link to reset your password: {reset_link}',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    html_message=html_message,
                    fail_silently=False,
                )
            except Exception as e:
                logger.error(f"Failed to send password reset email to {email}: {str(e)}")

        threading.Thread(target=_send_reset_email).start()

    except User.DoesNotExist:
        pass  # Don't reveal whether email exists

    return Response({'message': 'If an account exists with that email, a reset link has been sent.'})


@api_view(['POST'])
@permission_classes([AllowAny])
def confirm_password_reset(request, uidb64, token):
    """Validate reset token and set new password."""
    from django.contrib.auth.models import User
    from django.contrib.auth.tokens import default_token_generator
    from django.utils.http import urlsafe_base64_decode

    password = request.data.get('password')
    if not password or len(password) < 8:
        return Response({'error': 'Password must be at least 8 characters.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return Response({'error': 'Invalid reset link.'}, status=status.HTTP_400_BAD_REQUEST)

    if not default_token_generator.check_token(user, token):
        return Response({'error': 'Reset link has expired or is invalid.'}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(password)
    user.save()

    return Response({'message': 'Password has been reset successfully.'})


