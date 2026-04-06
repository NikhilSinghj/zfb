from rest_framework.permissions import BasePermission

from apps.users.models import Role


class IsAdmin(BasePermission):
    message = "You must be an Admin to perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == Role.ADMIN
        )


class IsAnalystOrAdmin(BasePermission):
    message = "You must be an Analyst or Admin to perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in [Role.ANALYST, Role.ADMIN]
        )


class IsViewer(BasePermission):
    """Read-only access. Viewers can GET but not mutate."""
    message = "Viewers have read-only access."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user.role in [Role.ANALYST, Role.ADMIN]