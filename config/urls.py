from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

def root_redirect(request):
    if request.user.is_authenticated:
        return redirect("matching:dashboard")
    return redirect("accounts:login")

urlpatterns = [
    path("", root_redirect, name="root_index"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("organizations/", include("organizations.urls")),
    path("verification/", include("verification.urls")),
    path("routes/", include("routes.urls")),
    path("matching/", include("matching.urls")),
    path("connections/", include("connections.urls")),
    path("chat/", include("chat.urls")),
    path("commutes/", include("commutes.urls")),
    path("safety/", include("safety.urls")),
    path("ratings/", include("ratings.urls")),
    path("communities/", include("communities.urls")),
    path("notifications/", include("notifications.urls")),
]
