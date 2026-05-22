from rest_framework import permissions


def role_name(user):
    if not user or not user.is_authenticated or not user.role:
        return ""
    return user.role.name


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (request.user.is_staff or role_name(request.user) == "admin"))


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and (request.user.is_staff or role_name(request.user) == "admin"))


class IsRelayRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and role_name(request.user) in {"relay", "admin"})


class IsCourierRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and role_name(request.user) in {"courier", "admin"})
