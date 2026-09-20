from django.urls import path
from . import views

app_name = "notifications"

urlpatterns = [
    path("", views.notification_list_view, name="list"),
    path("read/<int:notif_id>/", views.mark_read_action, name="mark_read"),
]
