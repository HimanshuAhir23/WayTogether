from django.db import models


class MatchResult(models.Model):
    route1 = models.ForeignKey("routes.CommuteRoute", on_delete=models.CASCADE, related_name="matches_as_route1")
    route2 = models.ForeignKey("routes.CommuteRoute", on_delete=models.CASCADE, related_name="matches_as_route2")
    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="match_results")
    
    dest_score = models.FloatField(default=0.0)
    origin_score = models.FloatField(default=0.0)
    time_score = models.FloatField(default=0.0)
    total_score = models.FloatField(default=0.0)
    
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-total_score"]
        unique_together = ("route1", "route2")

    def __str__(self):
        return f"Match {self.total_score}% ({self.route1.user.username} <-> {self.route2.user.username})"
