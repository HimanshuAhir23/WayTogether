from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CommuteRoute
from matching.models import MatchResult
from matching.services import compute_route_match


@login_required
def route_list_view(request):
    if not request.user.is_verified:
        messages.warning(request, "Your account must be verified by an Organization Admin before you can access routes.")
        return redirect("verification:status")

    routes = CommuteRoute.objects.filter(
        user=request.user, organization=request.user.active_organization
    )
    return render(request, "routes/list.html", {"routes": routes})


@login_required
def route_create_view(request):
    if not request.user.is_verified:
        messages.warning(request, "Your account must be verified by an Organization Admin before you can access routes.")
        return redirect("verification:status")

    if request.method == "POST":
        def get_float(key, default):
            val = request.POST.get(key)
            if val:
                try:
                    return float(val)
                except ValueError:
                    pass
            return default

        title = request.POST.get("title", "Daily Commute")
        origin_name = request.POST.get("origin_name", "Origin")
        origin_lat = get_float("origin_lat", 22.6869)
        origin_lng = get_float("origin_lng", 75.8727)
        
        dest_name = request.POST.get("dest_name", "Destination")
        dest_lat = get_float("dest_lat", 22.6288)
        dest_lng = get_float("dest_lng", 75.8053)
        
        travel_mode = request.POST.get("travel_mode", "passenger")
        dep_start = request.POST.get("departure_window_start", "08:00")
        dep_end = request.POST.get("departure_window_end", "08:30")
        days = request.POST.get("recurring_days", "Mon,Tue,Wed,Thu,Fri")
        willing_to_split_costs = request.POST.get("willing_to_split_costs") == "on"

        route = CommuteRoute.objects.create(
            user=request.user,
            organization=request.user.active_organization,
            title=title,
            origin_name=origin_name,
            origin_lat=origin_lat,
            origin_lng=origin_lng,
            dest_name=dest_name,
            dest_lat=dest_lat,
            dest_lng=dest_lng,
            travel_mode=travel_mode,
            departure_window_start=dep_start,
            departure_window_end=dep_end,
            recurring_days=days,
            willing_to_split_costs=willing_to_split_costs,
        )

        # Trigger background match calculation for this new route against existing org routes
        other_routes = CommuteRoute.objects.filter(
            organization=request.user.active_organization, is_active=True
        ).exclude(user=request.user)

        for other in other_routes:
            match_data = compute_route_match(route, other)
            if match_data and match_data["total_score"] > 20.0:  # Only index plausible matches (>20%)
                MatchResult.objects.update_or_create(
                    route1=route,
                    route2=other,
                    defaults={
                        "organization": request.user.active_organization,
                        "dest_score": match_data["dest_score"],
                        "origin_score": match_data["origin_score"],
                        "time_score": match_data["time_score"],
                        "total_score": match_data["total_score"],
                    }
                )

        messages.success(request, f"Route '{route.title}' created and matches generated!")
        return redirect("routes:list")

    return render(request, "routes/create.html")


@login_required
def route_delete_view(request, route_id):
    route = get_object_or_404(
        CommuteRoute, id=route_id, user=request.user, organization=request.user.active_organization
    )
    route.delete()
    messages.info(request, "Commute route deleted.")
    return redirect("routes:list")
