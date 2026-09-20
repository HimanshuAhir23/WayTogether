from rest_framework.exceptions import APIException
from rest_framework import status


class OrgAccessDenied(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Access denied. Action restricted to verified members of your active organization."
    default_code = "org_access_denied"


class VerificationRequiredError(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Identity verification is required before performing this action."
    default_code = "verification_required"
