from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import ConnectionRequest
from matching.models import MatchResult
from notifications.models import Notification

User = get_user_model()


@login_required
def connection_list_view(request):
    user = request.user
    org = user.active_organization

    pending_received = ConnectionRequest.objects.filter(
        receiver=user, organization=org, status="pending"
    )
    pending_sent = ConnectionRequest.objects.filter(
        sender=user, organization=org, status="pending"
    )
    accepted_connections = list(ConnectionRequest.objects.filter(
        organization=org, status="accepted"
    ).filter(Q(sender=user) | Q(receiver=user)))

    for conn in accepted_connections:
        conn.partner = conn.receiver if conn.sender == user else conn.sender

    return render(request, "connections/list.html", {
        "pending_received": pending_received,
        "pending_sent": pending_sent,
        "accepted_connections": accepted_connections,
    })


@login_required
def send_connection_request(request, target_user_id):
    target_user = get_object_or_404(User, id=target_user_id)
    org = request.user.active_organization

    if target_user.active_organization != org:
        messages.error(request, "Target user is in a different organization.")
        return redirect("matching:matches")

    if request.user == target_user:
        messages.error(request, "You cannot connect with yourself.")
        return redirect("matching:matches")

    # Check for existing request
    existing = ConnectionRequest.objects.filter(
        organization=org
    ).filter(
        Q(sender=request.user, receiver=target_user) |
        Q(sender=target_user, receiver=request.user)
    ).first()

    if existing:
        messages.info(request, f"Connection request already exists ({existing.status}).")
        return redirect("connections:list")

    match_id = request.POST.get("match_id")
    match_obj = MatchResult.objects.filter(id=match_id).first() if match_id else None
    note = request.POST.get("note", "Hi, let's coordinate our daily commute!")

    conn = ConnectionRequest.objects.create(
        sender=request.user,
        receiver=target_user,
        organization=org,
        route_match=match_obj,
        note=note,
        status="pending"
    )

    # Trigger notification
    Notification.objects.create(
        user=target_user,
        notification_type="connection",
        message=f"{request.user.get_full_name() or request.user.username} sent you a commute connection request.",
        link_url="/connections/"
    )

    messages.success(request, f"Connection request sent to {target_user.username}!")
    return redirect("connections:list")


@login_required
def accept_connection_request(request, conn_id):
    conn = get_object_or_404(ConnectionRequest, id=conn_id, receiver=request.user, status="pending")
    conn.status = "accepted"
    conn.save()

    Notification.objects.create(
        user=conn.sender,
        notification_type="connection",
        message=f"{request.user.get_full_name() or request.user.username} accepted your connection request!",
        link_url="/chat/"
    )

    messages.success(request, f"Connection accepted! You can now privately message {conn.sender.username}.")
    return redirect("connections:list")


@login_required
def decline_connection_request(request, conn_id):
    conn = get_object_or_404(ConnectionRequest, id=conn_id, receiver=request.user, status="pending")
    conn.status = "rejected"
    conn.save()
    messages.info(request, "Connection request declined.")
    return redirect("connections:list")
