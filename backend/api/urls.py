"""
URL routing for API endpoints.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    EventViewSet, RegistrationViewSet, admin_login,
    admin_registrations, admin_search, download_pdf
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
]


