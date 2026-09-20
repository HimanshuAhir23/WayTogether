from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import VerificationRequest
from core.permissions import IsOrgAdmin


@login_required
def verification_status_view(request):
    requests_list = VerificationRequest.objects.filter(user=request.user)
    return render(request, "verification/status.html", {"requests_list": requests_list})


@login_required
def submit_verification_view(request):
    if request.method == "POST":
        v_type = request.POST.get("verification_type", "email")
        doc_ref = request.POST.get("document_reference", "").strip()

        VerificationRequest.objects.create(
            user=request.user,
            organization=request.user.active_organization,
            verification_type=v_type,
            document_reference=doc_ref or f"REF-{request.user.id}-AUTO",
            status="pending"
        )
        messages.success(request, "Verification request submitted for admin review.")
        return redirect("verification:status")

    return render(request, "verification/submit.html")


@login_required
def admin_verification_queue(request):
    if not request.user.is_org_admin:
        messages.error(request, "Access restricted to Organization Administrators.")
        return redirect("matching:dashboard")

    pending_list = VerificationRequest.objects.filter(
        organization=request.user.active_organization, status="pending"
    )
    return render(request, "verification/admin_queue.html", {"pending_list": pending_list})


@login_required
def admin_approve_verification(request, req_id):
    if not request.user.is_org_admin:
        messages.error(request, "Access denied.")
        return redirect("matching:dashboard")

    v_req = get_object_or_404(VerificationRequest, id=req_id, organization=request.user.active_organization)
    v_req.approve()
    messages.success(request, f"Verified identity for member {v_req.user.username}.")
    return redirect("verification:admin_queue")


@login_required
def admin_reject_verification(request, req_id):
    if not request.user.is_org_admin:
        messages.error(request, "Access denied.")
        return redirect("matching:dashboard")

    v_req = get_object_or_404(VerificationRequest, id=req_id, organization=request.user.active_organization)
    reason = request.POST.get("reason", "Documents incomplete.")
    v_req.reject(reason=reason)
    messages.warning(request, f"Rejected verification for {v_req.user.username}.")
    return redirect("verification:admin_queue")
