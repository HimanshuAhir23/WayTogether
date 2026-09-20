from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CommunityPost, PostComment


@login_required
def community_feed_view(request):
    org = request.user.active_organization
    cat_filter = request.GET.get("category", "")

    posts = CommunityPost.objects.filter(organization=org)
    if cat_filter:
        posts = posts.filter(category=cat_filter)

    return render(request, "communities/feed.html", {
        "posts": posts,
        "selected_category": cat_filter,
    })


@login_required
def create_post_view(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        content = request.POST.get("content", "").strip()
        cat = request.POST.get("category", "general")

        if title and content:
            post = CommunityPost.objects.create(
                author=request.user,
                organization=request.user.active_organization,
                title=title,
                content=content,
                category=cat
            )
            messages.success(request, "Post published to community board.")
            return redirect("communities:detail", post_id=post.id)
        else:
            messages.error(request, "Title and content are required.")

    return render(request, "communities/create_post.html")


@login_required
def post_detail_view(request, post_id):
    post = get_object_or_404(CommunityPost, id=post_id, organization=request.user.active_organization)

    if request.method == "POST":
        text = request.POST.get("comment", "").strip()
        if text:
            PostComment.objects.create(
                post=post,
                author=request.user,
                content=text
            )
            messages.success(request, "Comment added.")
            return redirect("communities:detail", post_id=post.id)

    return render(request, "communities/detail.html", {"post": post})
