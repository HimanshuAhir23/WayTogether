from django.urls import path
from . import views

app_name = "communities"

urlpatterns = [
    path("", views.community_feed_view, name="feed"),
    path("create/", views.create_post_view, name="create_post"),
    path("post/<int:post_id>/", views.post_detail_view, name="detail"),
]
