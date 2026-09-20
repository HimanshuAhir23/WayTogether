from django.urls import path
from . import views

app_name = "verification"

urlpatterns = [
    path("status/", views.verification_status_view, name="status"),
    path("submit/", views.submit_verification_view, name="submit"),
    path("admin/queue/", views.admin_verification_queue, name="admin_queue"),
    path("admin/approve/<int:req_id>/", views.admin_approve_verification, name="admin_approve"),
    path("admin/reject/<int:req_id>/", views.admin_reject_verification, name="admin_reject"),
]
