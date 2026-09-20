from django.core.exceptions import PermissionDenied
from django.db import models


class OrgQuerySetMixin:
    """Mixin for views/QuerySets to automatically enforce organization-scoping.
    Filters querysets so users only see records belonging to their active organization.
    """

    org_field = "organization"

    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, "user", None)
        if not user or not user.is_authenticated:
            return qs.none()

        org = getattr(user, "active_organization", None)
        if not org:
            return qs.none()

        # Build filter kwargs dynamically based on org_field path
        filter_kwargs = {self.org_field: org}
        return qs.filter(**filter_kwargs)


class OrgAccessMixin:
    """View mixin that verifies the requesting user belongs to the target object's organization."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied("Authentication required.")
        
        if not request.user.active_organization:
            raise PermissionDenied("Active organization membership required.")

        return super().dispatch(request, *args, **kwargs)
