from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from routes.models import CommuteRoute
from matching.models import MatchResult
from connections.models import ConnectionRequest
from commutes.models import ActiveCommute


@login_required
def dashboard_view(request):
    user = request.user
    org = user.active_organization

    if not org:
        return redirect("accounts:profile")

    if not user.is_verified:
        messages.warning(request, "Your account must be verified by an Organization Admin before you can access the matching portal.")
        return redirect("verification:status")
    
    user_routes = CommuteRoute.objects.filter(user=user, organization=org)
    
    # Fetch top matches for user's routes within active org
    matches = MatchResult.objects.filter(
        organization=org
    ).filter(
        Q(route1__user=user) | Q(route2__user=user)
    ).exclude(
        route1__user=user, route2__user=user
    ).order_by("-total_score")[:6]

    # Process matches to extract counter-party info
    processed_matches = []
    for m in matches:
        counterpart_route = m.route2 if m.route1.user == user else m.route1
        existing_conn = ConnectionRequest.objects.filter(
            organization=org
        ).filter(
            Q(sender=user, receiver=counterpart_route.user) |
            Q(sender=counterpart_route.user, receiver=user)
        ).first()

        processed_matches.append({
            "match": m,
            "counterpart": counterpart_route.user,
            "counterpart_route": counterpart_route,
            "connection": existing_conn,
        })

    active_commutes = ActiveCommute.objects.filter(
        organization=org, status__in=["scheduled", "active"]
    ).filter(Q(driver=user) | Q(passenger=user))

    pending_connections_count = ConnectionRequest.objects.filter(
        receiver=user, organization=org, status="pending"
    ).count()

    return render(request, "matching/dashboard.html", {
        "user_routes_count": user_routes.count(),
        "processed_matches": processed_matches,
        "active_commutes": active_commutes,
        "pending_connections_count": pending_connections_count,
    })


@login_required
def match_discovery_view(request):
    user = request.user
    org = user.active_organization

    mode_filter = request.GET.get("travel_mode", "")
    
    if not user.is_verified:
        messages.warning(request, "Your account must be verified by an Organization Admin before you can access the matching portal.")
        return redirect("verification:status")
    
    matches = MatchResult.objects.filter(
        organization=org
    ).filter(
        Q(route1__user=user) | Q(route2__user=user)
    ).exclude(
        route1__user=user, route2__user=user
    ).order_by("-total_score")

    processed_matches = []
    for m in matches:
        counterpart_route = m.route2 if m.route1.user == user else m.route1
        
        if mode_filter and counterpart_route.travel_mode != mode_filter:
            continue

        existing_conn = ConnectionRequest.objects.filter(
            organization=org
        ).filter(
            Q(sender=user, receiver=counterpart_route.user) |
            Q(sender=counterpart_route.user, receiver=user)
        ).first()

        processed_matches.append({
            "match": m,
            "counterpart": counterpart_route.user,
            "counterpart_route": counterpart_route,
            "connection": existing_conn,
        })

    return render(request, "matching/matches.html", {
        "processed_matches": processed_matches,
        "selected_mode": mode_filter,
    })
