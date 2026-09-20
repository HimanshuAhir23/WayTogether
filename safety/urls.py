from django.urls import path
from . import views

app_name = "safety"

urlpatterns = [
    path("", views.safety_center_view, name="center"),
    path("contacts/add/", views.add_trusted_contact, name="add_contact"),
    path("contacts/delete/<int:contact_id>/", views.delete_trusted_contact, name="delete_contact"),
    path("sos/trigger/<int:commute_id>/", views.trigger_sos_alert, name="sos_trigger"),
    path("sos/resolve/<int:sos_id>/", views.resolve_sos_alert, name="sos_resolve"),
    path("report/<int:user_id>/", views.submit_report, name="submit_report"),
]
