from django.urls import path
from . import views

app_name = "commutes"

urlpatterns = [
    path("", views.commute_list_view, name="list"),
    path("create/<int:conn_id>/", views.commute_create_view, name="create"),
    path("detail/<int:commute_id>/", views.commute_detail_view, name="detail"),
    path("start/<int:commute_id>/", views.commute_start_action, name="start"),
    path("complete/<int:commute_id>/", views.commute_complete_action, name="complete"),
]
