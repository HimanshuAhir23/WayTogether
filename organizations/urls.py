from django.urls import path
from . import views

app_name = "organizations"

urlpatterns = [
    path("", views.organization_directory, name="directory"),
    path("<slug:slug>/", views.organization_detail, name="detail"),
]
