from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from commutes.models import ActiveCommute
from .models import CommuteRating


@login_required
def rate_commute_view(request, commute_id):
    commute = get_object_or_404(ActiveCommute, id=commute_id, organization=request.user.active_organization)
    if request.user not in [commute.driver, commute.passenger]:
        messages.error(request, "Unauthorized.")
        return redirect("commutes:list")

    rated_user = commute.passenger if request.user == commute.driver else commute.driver

    existing_rating = CommuteRating.objects.filter(commute=commute, rater=request.user).first()
    if existing_rating:
        messages.info(request, f"You have already submitted a rating for this commute.")
        return redirect("commutes:detail", commute_id=commute.id)

    if request.method == "POST":
        rel_score = int(request.POST.get("reliability_score", 5))
        beh_score = int(request.POST.get("behavior_score", 5))
        feedback = request.POST.get("feedback", "").strip()

        CommuteRating.objects.create(
            commute=commute,
            rater=request.user,
            rated_user=rated_user,
            reliability_score=rel_score,
            behavior_score=beh_score,
            feedback=feedback
        )

        messages.success(request, f"Thank you! Your rating for {rated_user.username} has been recorded.")
        return redirect("commutes:detail", commute_id=commute.id)

    return render(request, "ratings/rate.html", {
        "commute": commute,
        "rated_user": rated_user,
    })
