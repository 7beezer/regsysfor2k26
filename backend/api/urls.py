"""
URL routing for API endpoints.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    EventViewSet, RegistrationViewSet, admin_login,
    admin_registrations, admin_search, download_pdf,
    admin_events_with_counts, admin_event_participants, admin_event_pdf
)

router = DefaultRouter()
router.register(r'events', EventViewSet, basename='event')
router.register(r'register', RegistrationViewSet, basename='registration')

urlpatterns = [
    path('', include(router.urls)),
    path('admin/login/', admin_login, name='admin-login'),
    path('admin/registrations/', admin_registrations, name='admin-registrations'),
    path('admin/search/', admin_search, name='admin-search'),
    path('admin/registrations/<int:pk>/pdf/', download_pdf, name='download-pdf'),
    path('admin/events/', admin_events_with_counts, name='admin-events'),
    path('admin/events/<int:event_id>/participants/', admin_event_participants, name='admin-event-participants'),
    path('admin/events/<int:event_id>/pdf/', admin_event_pdf, name='admin-event-pdf'),
]


