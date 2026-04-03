"""
URL routing for API endpoints.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView
from .views import (
    SignUpView, EventViewSet, RegistrationViewSet,
    admin_login, admin_registrations,
    admin_events_with_counts, admin_event_participants,
    admin_registration_pdf, admin_event_pdf
)

router = DefaultRouter()
router.register(r'events', EventViewSet, basename='event')

# RegistrationViewSet is manually wired (not a ModelViewSet)
registration_view = RegistrationViewSet.as_view({
    'get': 'list',
    'post': 'create',
    'delete': 'destroy',
})

urlpatterns = [
    path('', include(router.urls)),
    path('auth/signup/', SignUpView.as_view(), name='auth-signup'),
    path('auth/login/', TokenObtainPairView.as_view(), name='auth-login'),
    path('registration/', registration_view, name='registration'),
    path('admin/login/', admin_login, name='admin-login'),
    path('admin/registrations/', admin_registrations, name='admin-registrations'),
    path('admin/registrations/<int:school_id>/pdf/', admin_registration_pdf, name='admin-registration-pdf'),
    path('admin/events/', admin_events_with_counts, name='admin-events'),
    path('admin/events/<int:event_id>/participants/', admin_event_participants, name='admin-event-participants'),
    path('admin/events/<int:event_id>/pdf/', admin_event_pdf, name='admin-event-pdf'),
]
