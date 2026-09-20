from django.db import models
from core.validators import validate_latitude, validate_longitude


class CommuteRoute(models.Model):
    TRAVEL_MODE_CHOICES = (
        ("driver", "Driver (Offering Ride)"),
        ("passenger", "Passenger (Seeking Ride)"),
        ("either", "Either / Flexible"),
    )

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="routes")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="routes")
    title = models.CharField(max_length=100, default="Daily Commute")
    
    origin_name = models.CharField(max_length=255, help_text="e.g. Palo Alto Residential Area")
    origin_lat = models.FloatField(validators=[validate_latitude])
    origin_lng = models.FloatField(validators=[validate_longitude])
    
    dest_name = models.CharField(max_length=255, help_text="e.g. Stanford Main Quad")
    dest_lat = models.FloatField(validators=[validate_latitude])
    dest_lng = models.FloatField(validators=[validate_longitude])
    
    travel_mode = models.CharField(max_length=20, choices=TRAVEL_MODE_CHOICES, default="passenger")
    departure_window_start = models.TimeField(help_text="Earliest departure time")
    departure_window_end = models.TimeField(help_text="Latest departure time")
    recurring_days = models.CharField(max_length=50, default="Mon,Tue,Wed,Thu,Fri")
    willing_to_split_costs = models.BooleanField(default=False, help_text="Willing to split travel expenses")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} - {self.user.username} ({self.origin_name} -> {self.dest_name})"
