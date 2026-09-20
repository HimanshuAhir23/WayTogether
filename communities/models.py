from django.db import models


class CommunityPost(models.Model):
    CATEGORY_CHOICES = (
        ("general", "General Commute Discussion"),
        ("tip", "Commuter Tips & Parking Advice"),
        ("request", "Carpool Inquiry"),
    )

    author = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="community_posts")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="community_posts")
    title = models.CharField(max_length=200)
    content = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="general")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} by {self.author.username} ({self.organization.code})"


class PostComment(models.Model):
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="post_comments")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.author.username} on #{self.post.id}"
