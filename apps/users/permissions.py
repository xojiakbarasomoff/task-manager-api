from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdmin(BasePermission):
    """Faqat ADMIN."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_admin
        )


class IsManagerOrAdmin(BasePermission):
    """MANAGER yoki ADMIN."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_manager
        )


class IsOwnerOrManagerReadOnly(BasePermission):
    """
    Object-level: o'zining yozuvi bo'lsa yoki manager/admin bo'lsa o'qishi mumkin;
    o'zgartirish uchun owner yoki admin bo'lishi kerak.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return obj.owner_id == request.user.id or request.user.is_manager
        return obj.owner_id == request.user.id or request.user.is_admin
