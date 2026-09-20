from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from connections.models import ConnectionRequest
from .models import ActiveCommute
from notifications.models import Notification


@login_required
def commute_list_view(request):
    user = request.user
    org = user.active_organization

    commutes = ActiveCommute.objects.filter(
        organization=org
    ).filter(Q(driver=user) | Q(passenger=user))

    return render(request, "commutes/list.html", {"commutes": commutes})


@login_required
def commute_create_view(request, conn_id):
    conn = get_object_or_404(ConnectionRequest, id=conn_id, status="accepted", organization=request.user.active_organization)
    
    if request.method == "POST":
        pickup_name = request.POST.get("public_pickup_name", "Campus Transit Hub")
        pickup_lat = float(request.POST.get("public_pickup_lat", 22.6288))
        pickup_lng = float(request.POST.get("public_pickup_lng", 75.8053))

        partner = conn.receiver if conn.sender == request.user else conn.sender
        driver = request.user if request.POST.get("role") == "driver" else partner
        passenger = partner if driver == request.user else request.user

        commute = ActiveCommute.objects.create(
            connection=conn,
            organization=request.user.active_organization,
            driver=driver,
            passenger=passenger,
            public_pickup_name=pickup_name,
            public_pickup_lat=pickup_lat,
            public_pickup_lng=pickup_lng,
            status="scheduled"
        )

        Notification.objects.create(
            user=partner,
            notification_type="commute",
            message=f"{request.user.username} scheduled a commute with you at {pickup_name}.",
            link_url=f"/commutes/detail/{commute.id}/"
        )

        messages.success(request, f"Commute scheduled! Public pickup point set to '{pickup_name}'.")
        return redirect("commutes:detail", commute_id=commute.id)

    return render(request, "commutes/create.html", {"connection": conn})


@login_required
def commute_detail_view(request, commute_id):
    commute = get_object_or_404(ActiveCommute, id=commute_id, organization=request.user.active_organization)
    if request.user not in [commute.driver, commute.passenger] and not request.user.is_org_admin:
        messages.error(request, "Unauthorized to view this commute.")
        return redirect("commutes:list")

    partner = commute.passenger if request.user == commute.driver else commute.driver
    return render(request, "commutes/detail.html", {
        "commute": commute,
        "partner": partner,
    })


@login_required
def commute_start_action(request, commute_id):
    commute = get_object_or_404(ActiveCommute, id=commute_id, organization=request.user.active_organization)
    if request.user not in [commute.driver, commute.passenger]:
        messages.error(request, "Unauthorized.")
        return redirect("commutes:list")

    commute.start()
    partner = commute.passenger if request.user == commute.driver else commute.driver

    Notification.objects.create(
        user=partner,
        notification_type="commute",
        message=f"{request.user.username} started the commute trip!",
        link_url=f"/commutes/detail/{commute.id}/"
    )

    messages.success(request, "Commute is now LIVE. SOS Panic button is active.")
    return redirect("commutes:detail", commute_id=commute.id)


@login_required
def commute_complete_action(request, commute_id):
    commute = get_object_or_404(ActiveCommute, id=commute_id, organization=request.user.active_organization)
    if request.user not in [commute.driver, commute.passenger]:
        messages.error(request, "Unauthorized.")
        return redirect("commutes:list")

    commute.complete()
    partner = commute.passenger if request.user == commute.driver else commute.driver

    Notification.objects.create(
        user=partner,
        notification_type="commute",
        message=f"Commute completed! Please leave a rating for {request.user.username}.",
        link_url=f"/ratings/rate/{commute.id}/"
    )

    messages.success(request, "Commute completed! Please rate your trip partner.")
    return redirect("ratings:rate", commute_id=commute.id)
