from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.chat_inbox_view, name="inbox"),
    path("send/<int:conn_id>/", views.send_message_api, name="send_api"),
    path("fetch/<int:conn_id>/", views.fetch_messages_api, name="fetch_api"),
]
