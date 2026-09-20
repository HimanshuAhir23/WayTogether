from django.urls import path
from . import views

app_name = "ratings"

urlpatterns = [
    path("rate/<int:commute_id>/", views.rate_commute_view, name="rate"),
]
