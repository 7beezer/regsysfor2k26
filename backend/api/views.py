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
from sheets.enhanced_sync import sync_registration_to_sheets as enhanced_sync_registration_to_sheets
from sheets.sync import delete_registration_from_sheets
from emails.service import send_registration_email, send_registration_update_email
import threading
import logging

logger = logging.getLogger(__name__)


class SignUpView(generics.CreateAPIView):
    """Create a new school account (User + Registration)."""
    permission_classes = [AllowAny]
    serializer_class = SignUpSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        registration = serializer.save()

        # Sync to Google Sheets (non-blocking)
        try:
            enhanced_sync_registration_to_sheets(registration)
        except Exception as e:
            logger.error(f"Failed to sync registration {registration.school_code} to Sheets: {str(e)}")

        # Send email (non-blocking)
        try:
            send_registration_email(registration)
        except Exception as e:
            logger.error(f"Failed to send email for registration {registration.school_code}: {str(e)}")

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
        try:
            enhanced_sync_registration_to_sheets(registration)
        except Exception as e:
            logger.error(f"Failed to sync registration {registration.school_code} to Sheets: {str(e)}")

        # Send update email (non-blocking)
        try:
            send_registration_update_email(registration)
        except Exception as e:
            logger.error(f"Failed to send update email for registration {registration.school_code}: {str(e)}")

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

        t = threading.Thread(target=_cleanup, daemon=True)
        t.start()

        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([AllowAny])
def admin_login(request):
    """Simple password-based admin login."""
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
