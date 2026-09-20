from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import TrustedContact, SOSAlert, Report
from commutes.models import ActiveCommute
from notifications.models import Notification
from accounts.models import User


@login_required
def safety_center_view(request):
    user = request.user
    contacts = TrustedContact.objects.filter(user=user)
    my_sos_alerts = SOSAlert.objects.filter(user=user)
    
    # Org admin views active alerts and pending reports across the organization
    org_alerts = []
    org_reports = []
    if user.is_org_admin:
        org_alerts = SOSAlert.objects.filter(organization=user.active_organization, status="active")
        org_reports = Report.objects.filter(organization=user.active_organization, status="pending")

    return render(request, "safety/center.html", {
        "contacts": contacts,
        "my_sos_alerts": my_sos_alerts,
        "org_alerts": org_alerts,
        "org_reports": org_reports,
    })


@login_required
def add_trusted_contact(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        phone = request.POST.get("phone_number", "").strip()
        email = request.POST.get("email", "").strip()
        rel = request.POST.get("relationship", "Friend")

        if name and phone:
            TrustedContact.objects.create(
                user=request.user,
                name=name,
                phone_number=phone,
                email=email,
                relationship=rel
            )
            messages.success(request, f"Trusted contact {name} added successfully.")
        else:
            messages.error(request, "Name and Phone number are required.")
    return redirect("safety:center")


@login_required
def delete_trusted_contact(request, contact_id):
    contact = get_object_or_404(TrustedContact, id=contact_id, user=request.user)
    contact.delete()
    messages.info(request, "Trusted contact removed.")
    return redirect("safety:center")


@login_required
def trigger_sos_alert(request, commute_id):
    commute = get_object_or_404(ActiveCommute, id=commute_id, organization=request.user.active_organization)
    lat = float(request.POST.get("lat", 22.6288))
    lng = float(request.POST.get("lng", 75.8053))

    sos = SOSAlert.objects.create(
        commute=commute,
        user=request.user,
        organization=request.user.active_organization,
        location_lat=lat,
        location_lng=lng,
        status="active"
    )

    # Notify all Org Admins of immediate emergency
    org_admins = User.objects.filter(
        active_organization=request.user.active_organization,
        memberships__role="admin"
    )
    for admin in org_admins:
        Notification.objects.create(
            user=admin,
            notification_type="safety",
            message=f"EMERGENCY SOS: Member {request.user.username} activated SOS panic during Commute #{commute.id}!",
            link_url="/safety/"
        )

    messages.error(request, f"EMERGENCY SOS ALERT ACTIVATED! Organization Admins and your Trusted Contacts have been alerted.")
    return redirect("commutes:detail", commute_id=commute.id)


@login_required
def resolve_sos_alert(request, sos_id):
    sos = get_object_or_404(SOSAlert, id=sos_id, organization=request.user.active_organization)
    if request.user == sos.user or request.user.is_org_admin:
        sos.status = "resolved"
        sos.resolved_at = timezone.now()
        sos.save()
        messages.success(request, "SOS Alert resolved.")
    return redirect("safety:center")


@login_required
def submit_report(request, user_id):
    reported_user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        reason = request.POST.get("reason", "Inappropriate Behavior")
        description = request.POST.get("description", "")
        commute_id = request.POST.get("commute_id")
        commute_obj = ActiveCommute.objects.filter(id=commute_id).first() if commute_id else None

        Report.objects.create(
            reporter=request.user,
            reported_user=reported_user,
            organization=request.user.active_organization,
            commute=commute_obj,
            reason=reason,
            description=description,
            status="pending"
        )
        messages.warning(request, f"Report submitted against {reported_user.username} for Org Admin review.")
        return redirect("matching:dashboard")

    return render(request, "safety/report.html", {"reported_user": reported_user})
