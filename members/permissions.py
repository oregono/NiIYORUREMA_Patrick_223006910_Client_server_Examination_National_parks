
from rest_framework.permissions import BasePermission


class IsVisitor(BasePermission):
    """Allow authenticated visitors only."""

    def has_permission(self, request, view):
        user = request.user
        profile = getattr(user, 'profile', None)

        return (
            user
            and user.is_authenticated
            and profile is not None
            and profile.role == 'VISITOR'
        )


class IsRanger(BasePermission):
    """Allow authenticated rangers only."""

    def has_permission(self, request, view):
        user = request.user
        profile = getattr(user, 'profile', None)

        return (
            user
            and user.is_authenticated
            and profile is not None
            and profile.role == 'RANGER'
        )
