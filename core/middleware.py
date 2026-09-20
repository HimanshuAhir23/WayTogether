import logging

logger = logging.getLogger("security.audit")


class AuditLoggingMiddleware:
    """Logs sensitive user requests and organization context for security auditing."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user_str = str(request.user) if request.user.is_authenticated else "Anonymous"
        org_str = (
            str(request.user.active_organization)
            if request.user.is_authenticated and request.user.active_organization
            else "None"
        )
        
        response = self.get_response(request)
        
        # Log non-GET mutations or security sensitive paths
        if request.method in ["POST", "PUT", "PATCH", "DELETE"] or "safety" in request.path:
            logger.info(
                f"[Audit] Method={request.method} Path={request.path} User={user_str} Org={org_str} Status={response.status_code}"
            )
            
        return response
