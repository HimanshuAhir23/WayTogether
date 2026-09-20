from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class CommuteRating(models.Model):
    commute = models.ForeignKey("commutes.ActiveCommute", on_delete=models.CASCADE, related_name="ratings")
    rater = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="given_ratings")
    rated_user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="received_ratings")

    reliability_score = models.IntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Punctuality and trip commitment (1 to 5 stars)",
    )
    behavior_score = models.IntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Respectfulness and communication (1 to 5 stars)",
    )
    feedback = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("commute", "rater")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Rating by {self.rater.username} for {self.rated_user.username} (Rel:{self.reliability_score}, Beh:{self.behavior_score})"
