from rest_framework.permissions import BasePermission, SAFE_METHODS


class TaskPermission(BasePermission):
    """
    Task permission rules:
      - List/Retrieve: hamma autentifikatsiya bo'lganlar; lekin USER faqat
        o'ziga tegishli (owner yoki assignee) tasklarni ko'radi (filter view ichida).
      - Create: MANAGER va ADMIN.
      - Update/Delete: owner, assignee (faqat status uchun), yoki ADMIN.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        if view.action == "create":
            return request.user.is_manager  # MANAGER yoki ADMIN
        return True  # objektga bog'liq tekshiruv `has_object_permission`-da

    def has_object_permission(self, request, view, obj):
        user = request.user

        if request.method in SAFE_METHODS:
            if user.is_manager:
                return True
            return obj.owner_id == user.id or obj.assignee_id == user.id

        # Write actions
        if user.is_admin:
            return True
        if obj.owner_id == user.id:
            return True
        # Assignee faqat statusni o'zgartira oladi
        if obj.assignee_id == user.id and request.method in ("PATCH", "PUT"):
            allowed = {"status"}
            return set(request.data.keys()).issubset(allowed)
        return False


class CategoryPermission(BasePermission):
    """Categoriyalar: hamma o'qiy oladi, faqat manager/admin yoza oladi."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_manager
