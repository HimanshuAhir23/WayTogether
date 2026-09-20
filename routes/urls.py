from django.urls import path
from . import views

app_name = "routes"

urlpatterns = [
    path("", views.route_list_view, name="list"),
    path("create/", views.route_create_view, name="create"),
    path("delete/<int:route_id>/", views.route_delete_view, name="delete"),
]
