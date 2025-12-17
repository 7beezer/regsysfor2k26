"""
API views for CODE2K26 Registration System with optimized deletion and crash prevention.
"""
from django.conf import settings
from django.db import transaction
from django.db import models as dj_models
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Event, Registration, Participant
from .serializers import (
    EventSerializer, RegistrationSerializer, RegistrationCreateSerializer,
    RegistrationUpdateSerializer
)
from .permissions import AdminOnly
from sheets.sync import sync_registration_to_sheets, delete_registration_from_sheets
from sheets.enhanced_sync import sync_registration_to_sheets as enhanced_sync_registration_to_sheets
from emails.service import send_registration_email, send_registration_update_email
# Lazy import for PDF generator (WeasyPrint may not be available)
from pathlib import Path
import os
import threading
import logging

logger = logging.getLogger(__name__)


class EventViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing events."""
    queryset = Event.objects.filter(is_active=True)
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    pagination_class = None  # Disable pagination for events (few events)


class RegistrationViewSet(viewsets.ModelViewSet):
    """ViewSet for registration operations."""
    queryset = Registration.objects.prefetch_related('participants__event').all()
    permission_classes = [AllowAny]  # Public registration, admin for edit/delete
    
    def get_serializer_class(self):
        if self.action == 'create':
            return RegistrationCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return RegistrationUpdateSerializer
        return RegistrationSerializer
    
    def get_permissions(self):
        """Override permissions for admin-only actions."""
        # Delete always requires admin
        # Update/partial_update can be public if accessed by registration_id, admin if by pk
        if self.action == 'destroy':
            return [AdminOnly()]
        return super().get_permissions()
    
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """Create a new registration with participants."""
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            registration = serializer.save()
        except Exception as e:
            # Log the actual error for debugging
            logger.error(f"Registration creation error: {str(e)}", exc_info=True)
            # Re-raise to return proper error response
            raise
        
        # Sync to Google Sheets (non-blocking, log errors)
        try:
            enhanced_sync_registration_to_sheets(registration)
        except Exception as e:
            logger.error(f"Failed to sync registration {registration.registration_id} to Sheets: {str(e)}")
        
        # Send email (non-blocking, log errors)
        try:
            send_registration_email(registration)
        except Exception as e:
            logger.error(f"Failed to send email for registration {registration.registration_id}: {str(e)}")
        
        response_serializer = RegistrationSerializer(registration)

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    def retrieve(self, request, *args, **kwargs):
        """Retrieve a registration by ID or registration_id."""
        registration_id = kwargs.get('pk')
        try:
            registration = Registration.objects.prefetch_related('participants__event').get(
                registration_id=registration_id
            )
        except Registration.DoesNotExist:
            try:
                registration = Registration.objects.prefetch_related('participants__event').get(
                    pk=registration_id
                )
            except Registration.DoesNotExist:
                return Response(
                    {'error': 'Registration not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        serializer = self.get_serializer(registration)
        return Response(serializer.data)
    
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        """Update a registration. Public if accessed by registration_id, admin if by pk."""
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        lookup_value = self.kwargs[lookup_url_kwarg]
        
        # Determine if this is admin access (numeric pk) or public access (registration_id)
        is_numeric_id = False
        try:
            int(lookup_value)
            is_numeric_id = True
        except ValueError:
            pass
        
        # If accessing by numeric ID (admin panel), require admin auth
        if is_numeric_id:
            auth_header = request.headers.get('Authorization', '')
            if not (auth_header.startswith('Bearer') and auth_header.replace('Bearer ', '').strip() == 'authenticated'):
                return Response(
                    {'error': 'Admin authentication required for this operation'},
                    status=status.HTTP_403_FORBIDDEN
                )
            # Get by pk for admin
            try:
                instance = Registration.objects.prefetch_related('participants__event').get(pk=lookup_value)
            except Registration.DoesNotExist:
                return Response(
                    {'error': 'Registration not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Public access by registration_id
            try:
                instance = Registration.objects.prefetch_related('participants__event').get(registration_id=lookup_value)
            except Registration.DoesNotExist:
                return Response(
                    {'error': 'Registration not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        
        registration = serializer.save()
        
        # Sync to Google Sheets (enhanced sync for both main and event worksheets)
        try:
            enhanced_sync_registration_to_sheets(registration)
        except Exception as e:
            logger.error(f"Failed to sync registration {registration.registration_id} to Sheets: {str(e)}")
        
        # Send update email
        try:
            send_registration_update_email(registration)
        except Exception as e:
            logger.error(f"Failed to send update email for registration {registration.registration_id}: {str(e)}")
        
        response_serializer = RegistrationSerializer(registration)

        return Response(response_serializer.data)
    
    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        """
        Optimized deletion of a registration.
        Fast response by doing cleanup asynchronously.
        """
        instance = self.get_object()
        registration_id = instance.registration_id
        
        # Store registration data before deletion for cleanup
        registration_data = {
            'registration_id': registration_id,
            'school_email': instance.school_email,
            'school_name': instance.school_name,
        }
        
        # Delete the database record first (fast)
        instance.delete()
        
        # Start background cleanup (non-blocking)
        cleanup_thread = threading.Thread(
            target=self._background_cleanup,
            args=(registration_data,),
            daemon=True
        )
        cleanup_thread.start()
        
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    def _background_cleanup(self, registration_data):
        """
        Background cleanup of PDF files and Google Sheets sync.
        Runs in a separate thread to not block the main request.
        """
        registration_id = registration_data['registration_id']
        
        try:
            # Delete the PDF file if it exists (non-blocking)
            self._delete_pdf_file(registration_id)
        except Exception as e:
            logger.error(f"Failed to delete PDF file for registration {registration_id}: {str(e)}")
        
        try:
            # Delete from Google Sheets (non-blocking)
            # Create a minimal registration object for sheets deletion
            temp_registration = type('TempRegistration', (), {
                'registration_id': registration_id,
                'school_email': registration_data.get('school_email', ''),
                'school_name': registration_data.get('school_name', ''),
            })()
            delete_registration_from_sheets(temp_registration)
        except Exception as e:
            logger.error(f"Failed to delete registration {registration_id} from Sheets: {str(e)}")
    
    def _delete_pdf_file(self, registration_id):
        """Helper method to delete PDF file with proper error handling."""
        try:
            media_root = getattr(settings, 'MEDIA_ROOT', None) or getattr(settings, 'STATIC_ROOT', None) or Path(settings.BASE_DIR)
            pdf_path = Path(media_root) / 'pdfs' / f"CODE2K26_Registration_{registration_id}.pdf"
            if pdf_path.exists():
                os.remove(pdf_path)
                logger.info(f"Successfully deleted PDF file for registration {registration_id}")
        except Exception as e:
            logger.error(f"Error deleting PDF file for registration {registration_id}: {str(e)}")


@api_view(['POST'])
@permission_classes([AllowAny])
def admin_login(request):
    """Simple password-based admin login (brute force protection via frontend cooldown)."""
    password = request.data.get('password')
    
    if password == settings.ADMIN_PASSWORD:
        # Return success (in production, use proper JWT/session auth)
        return Response({'success': True, 'message': 'Login successful'})
    
    return Response(
        {'success': False, 'error': 'Invalid password'},
        status=status.HTTP_401_UNAUTHORIZED
    )


@api_view(['GET'])
@permission_classes([AdminOnly])
def admin_registrations(request):
    """List all registrations for admin."""
    search_query = request.query_params.get('search', '')
    queryset = Registration.objects.prefetch_related('participants__event').all()
    
    if search_query:
        queryset = queryset.filter(
            dj_models.Q(registration_id__icontains=search_query) |
            dj_models.Q(school_code__icontains=search_query) |
            dj_models.Q(school_name__icontains=search_query) |
            dj_models.Q(school_email__icontains=search_query)
        )
    
    # Use pagination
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
def admin_search(request):
    """Search registrations by registration ID or school code."""
    query = request.query_params.get('q', '')
    
    if not query:
        return Response({'error': 'Query parameter "q" is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    from django.db.models import Q
    
    try:
        registration = Registration.objects.prefetch_related('participants__event').get(
            Q(registration_id=query) | Q(school_code=query)
        )
        serializer = RegistrationSerializer(registration)
        return Response(serializer.data)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found'}, status=status.HTTP_404_NOT_FOUND)
    except Registration.MultipleObjectsReturned:
        return Response({'error': 'Multiple registrations found'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AdminOnly])
def download_pdf(request, pk):
    """Generate and download PDF for a registration."""
    try:
        registration = Registration.objects.prefetch_related('participants__event').get(pk=pk)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found'}, status=status.HTTP_404_NOT_FOUND)
    
    try:
        # Lazy import to avoid issues if FPDF is not properly installed
        from pdf.generator import generate_registration_pdf
        pdf_response = generate_registration_pdf(registration)
        return pdf_response
    except Exception as e:
        logger.error(f"Failed to generate PDF for registration {registration.registration_id}: {str(e)}", exc_info=True)
        return Response(
            {'error': f'Failed to generate PDF: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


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
                'registration_id': participant.registration.registration_id,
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
def admin_event_pdf(request, event_id):
    """Generate and download PDF for all participants in an event."""
    try:
        event = Event.objects.get(id=event_id, is_active=True)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)
    
    try:
        # Lazy import to avoid issues if FPDF is not properly installed
        from pdf.generator import generate_event_participants_pdf
        pdf_response = generate_event_participants_pdf(event)
        return pdf_response
    except Exception as e:
        logger.error(f"Failed to generate PDF for event {event.name}: {str(e)}", exc_info=True)
        return Response(
            {'error': f'Failed to generate PDF: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
