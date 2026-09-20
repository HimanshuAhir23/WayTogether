from django.db import models
from django.core.exceptions import ValidationError


class ConnectionRequest(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("cancelled", "Cancelled"),
    )

    sender = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="sent_connection_requests")
    receiver = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="received_connection_requests")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="connections")
    route_match = models.ForeignKey("matching.MatchResult", on_delete=models.SET_NULL, null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    note = models.CharField(max_length=255, blank=True, default="Hi, let's coordinate our commute!")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        unique_together = ("sender", "receiver", "organization")

    def __str__(self):
        return f"Connection {self.sender.username} -> {self.receiver.username} [{self.status}]"

    def clean(self):
        if self.sender == self.receiver:
            raise ValidationError("You cannot send a connection request to yourself.")
        if self.sender.active_organization_id != self.receiver.active_organization_id:
            raise ValidationError("Connections can only be formed between members of the same organization.")
