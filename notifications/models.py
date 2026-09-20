from django.db import models


class Notification(models.Model):
    TYPE_CHOICES = (
        ("connection", "Connection Request"),
        ("chat", "New Message"),
        ("commute", "Commute Update"),
        ("safety", "Safety Alert"),
        ("system", "System Notice"),
    )

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="notifications")
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="system")
    message = models.CharField(max_length=255)
    link_url = models.CharField(max_length=255, blank=True, default="")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Notification to {self.user.username}: {self.message[:30]}"
