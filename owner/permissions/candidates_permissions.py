# owner/permissions/candidates_permissions.py
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrStaff(BasePermission):
    """
    Only OWNER role user or staff can access.
    You already have Profile.role; we will check request.user.profile.role if exists.
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False):
            return True

        profile = getattr(request.user, "profile", None)
        role = getattr(profile, "role", None)
        return str(role).lower() in ["owner", "landlord"]  # adjust if your enum uses OWNER
