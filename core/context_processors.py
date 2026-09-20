from verification.models import VerificationRequest

def admin_queue_count(request):
    if request.user.is_authenticated and getattr(request.user, 'is_org_admin', False):
        count = VerificationRequest.objects.filter(organization=request.user.active_organization, status="pending").count()
        return {"admin_queue_count": count}
    return {}
