from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrOperator(BasePermission):
    """Authenticated users read; staff and members of Operador can write."""

    message = "Solo administración u operadores pueden modificar estos datos."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return user.is_staff
        return user.is_staff or user.groups.filter(name="Operador").exists()
