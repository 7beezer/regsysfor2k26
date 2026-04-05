"""
Custom throttle classes for brute-force protection.
"""
from rest_framework.throttling import SimpleRateThrottle


class LoginThrottle(SimpleRateThrottle):
    """Throttle login attempts by IP — 10/minute."""
    scope = 'login'

    def get_cache_key(self, request, view):
        return self.cache_format % {
            'scope': self.scope,
            'ident': self.get_ident(request),
        }


class SignUpThrottle(SimpleRateThrottle):
    """Throttle signup attempts by IP — 5/minute."""
    scope = 'signup'

    def get_cache_key(self, request, view):
        return self.cache_format % {
            'scope': self.scope,
            'ident': self.get_ident(request),
        }
