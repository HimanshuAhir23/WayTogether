from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    phone_number = models.CharField(max_length=20, blank=True, default="")
    active_organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="active_users",
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Designates whether the user's organization identity has been verified.",
    )
    bio = models.TextField(blank=True, default="")
    avatar_url = models.URLField(blank=True, default="")
    emergency_contact_name = models.CharField(max_length=100, blank=True, default="")
    emergency_contact_phone = models.CharField(max_length=20, blank=True, default="")

    def __str__(self):
        org_code = self.active_organization.code if self.active_organization else "NoOrg"
        return f"{self.get_full_name() or self.username} ({org_code})"

    @property
    def is_org_admin(self):
        if not self.active_organization:
            return False
        from organizations.models import OrganizationMembership

        return OrganizationMembership.objects.filter(
            user=self,
            organization=self.active_organization,
            role="admin",
            status="active",
        ).exists()

    @property
    def average_rating(self):
        from ratings.models import CommuteRating

        ratings = CommuteRating.objects.filter(rated_user=self)
        if not ratings.exists():
            return 5.0  # Default clean record
        total = sum((r.reliability_score + r.behavior_score) / 2.0 for r in ratings)
        return round(total / ratings.count(), 1)
