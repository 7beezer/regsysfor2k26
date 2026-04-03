"""
Custom permissions for CODE2K26 Registration System.
"""
from rest_framework import permissions


class AdminOnly(permissions.BasePermission):
    """Uses custom AdminToken header to avoid JWT interception."""
    def has_permission(self, request, view):
        return request.headers.get('AdminToken', '') == 'authenticated'
