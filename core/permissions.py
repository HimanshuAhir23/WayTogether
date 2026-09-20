from rest_framework import permissions


class IsOrgMember(permissions.BasePermission):
    """Permission check ensuring user belongs to an active organization."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.active_organization_id
        )


class IsVerifiedOrgMember(permissions.BasePermission):
    """Permission check ensuring user is an authenticated and verified member of their active organization."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.active_organization_id
            and getattr(request.user, "is_verified", False)
        )


class IsOrgAdmin(permissions.BasePermission):
    """Permission check ensuring user is an administrator of their active organization or a superuser."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.is_superuser:
            return True
        return bool(
            request.user.active_organization_id
            and getattr(request.user, "is_org_admin", False)
        )
