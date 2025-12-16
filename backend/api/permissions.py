"""
Custom permissions for CODE2K26 Registration System.
"""
from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow read-only access to anyone,
    but require admin authentication for write operations.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        # Check if admin token is present in headers
        auth_header = request.headers.get('Authorization', '')
        return auth_header.startswith('Bearer') and auth_header.replace('Bearer ', '').strip() == 'authenticated'


class AdminOnly(permissions.BasePermission):
    """Permission to allow only admin access using simple token."""
    def has_permission(self, request, view):
        auth_header = request.headers.get('Authorization', '')
        return auth_header.startswith('Bearer') and auth_header.replace('Bearer ', '').strip() == 'authenticated'
