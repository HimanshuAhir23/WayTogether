from django.db import models
from django.utils import timezone


class VerificationRequest(models.Model):
    TYPE_CHOICES = (
        ("email", "Domain Email Verification"),
        ("document", "ID Card Reference Verification"),
    )
    STATUS_CHOICES = (
        ("pending", "Pending Verification"),
        ("verified", "Verified"),
        ("rejected", "Rejected"),
    )

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="verification_requests")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="verification_requests")
    verification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="email")
    document_reference = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Safe reference identifier; raw government IDs are never stored.",
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    requested_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        ordering = ["-requested_at"]

    def __str__(self):
        return f"Verification ({self.user.username} - {self.status})"

    def approve(self):
        self.status = "verified"
        self.verified_at = timezone.now()
        self.save()
        self.user.is_verified = True
        self.user.save(update_fields=["is_verified"])

    def reject(self, reason="Verification document could not be validated."):
        self.status = "rejected"
        self.rejection_reason = reason
        self.save()
        self.user.is_verified = False
        self.user.save(update_fields=["is_verified"])
