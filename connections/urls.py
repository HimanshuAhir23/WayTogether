from django.urls import path
from . import views

app_name = "connections"

urlpatterns = [
    path("", views.connection_list_view, name="list"),
    path("send/<int:target_user_id>/", views.send_connection_request, name="send"),
    path("accept/<int:conn_id>/", views.accept_connection_request, name="accept"),
    path("decline/<int:conn_id>/", views.decline_connection_request, name="decline"),
]
