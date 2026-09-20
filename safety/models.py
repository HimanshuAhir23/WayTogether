from django.db import models
from core.validators import validate_latitude, validate_longitude


class TrustedContact(models.Model):
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="trusted_contacts")
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True, default="")
    relationship = models.CharField(max_length=50, blank=True, default="Family/Friend")

    def __str__(self):
        return f"{self.name} ({self.phone_number}) - contact for {self.user.username}"


class SOSAlert(models.Model):
    STATUS_CHOICES = (
        ("active", "Active Emergency"),
        ("resolved", "Resolved"),
        ("false_alarm", "False Alarm"),
    )

    commute = models.ForeignKey("commutes.ActiveCommute", on_delete=models.CASCADE, related_name="sos_alerts")
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="sos_alerts")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="sos_alerts")
    
    location_lat = models.FloatField(null=True, blank=True, validators=[validate_latitude])
    location_lng = models.FloatField(null=True, blank=True, validators=[validate_longitude])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"EMERGENCY SOS #{self.id} triggered by {self.user.username} [{self.status}]"


class Report(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending Review"),
        ("reviewed", "Reviewed"),
        ("action_taken", "Action Taken / Sanctioned"),
    )

    reporter = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="submitted_reports")
    reported_user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="received_reports")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="reports")
    commute = models.ForeignKey("commutes.ActiveCommute", on_delete=models.SET_NULL, null=True, blank=True)
    
    reason = models.CharField(max_length=100)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Report by {self.reporter.username} against {self.reported_user.username} [{self.status}]"
