from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsManager(BasePermission):
    """Managers are users with the Django 'staff' flag."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class IsManagerOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return request.method in SAFE_METHODS or user.is_staff
