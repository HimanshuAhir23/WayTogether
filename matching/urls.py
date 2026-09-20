from django.urls import path
from . import views

app_name = "matching"

urlpatterns = [
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("matches/", views.match_discovery_view, name="matches"),
]
