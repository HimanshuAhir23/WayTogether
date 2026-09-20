from django.db import models
from django.utils import timezone
from core.validators import validate_latitude, validate_longitude


class ActiveCommute(models.Model):
    STATUS_CHOICES = (
        ("scheduled", "Scheduled"),
        ("active", "Active / In Transit"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    )

    connection = models.ForeignKey("connections.ConnectionRequest", on_delete=models.CASCADE, related_name="commutes")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="commutes")
    driver = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="driver_commutes")
    passenger = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="passenger_commutes")
    route = models.ForeignKey("routes.CommuteRoute", on_delete=models.SET_NULL, null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="scheduled")
    scheduled_time = models.DateTimeField(default=timezone.now)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)

    public_pickup_name = models.CharField(
        max_length=255,
        default="Public Transit Hub / Campus Gate A",
        help_text="Safe public pickup spot; exact home addresses are hidden.",
    )
    public_pickup_lat = models.FloatField(null=True, blank=True, validators=[validate_latitude])
    public_pickup_lng = models.FloatField(null=True, blank=True, validators=[validate_longitude])

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scheduled_time"]

    def __str__(self):
        return f"Commute #{self.id} ({self.driver.username} & {self.passenger.username}) [{self.status}]"

    def start(self):
        self.status = "active"
        self.start_time = timezone.now()
        self.save()

    def complete(self):
        self.status = "completed"
        self.end_time = timezone.now()
        self.save()

    def cancel(self):
        self.status = "cancelled"
        self.end_time = timezone.now()
        self.save()
