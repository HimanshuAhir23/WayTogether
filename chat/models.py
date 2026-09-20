from django.db import models
from django.core.exceptions import PermissionDenied


class ChatMessage(models.Model):
    connection = models.ForeignKey("connections.ConnectionRequest", on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="sent_messages")
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Msg from {self.sender.username} at {self.created_at.strftime('%H:%M')}"

    def save(self, *args, **kwargs):
        # Security barrier: messaging is ONLY permitted if connection status is 'accepted'
        if self.connection.status != "accepted":
            raise PermissionDenied("Private communication is restricted to accepted connections.")
        if self.sender not in [self.connection.sender, self.connection.receiver]:
            raise PermissionDenied("Sender is not a party to this connection.")
        super().save(*args, **kwargs)
