from django.db import models
from django.utils.text import slugify


class Organization(models.Model):
    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    code = models.CharField(max_length=50, unique=True, help_text="Short unique organization identifier e.g. STANFORD")
    logo_url = models.URLField(blank=True, default="")
    location_name = models.CharField(max_length=255, blank=True, default="Main Campus / HQ")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class OrganizationDomain(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="domains")
    domain = models.CharField(max_length=100, unique=True, help_text="e.g. stanford.edu")

    def __str__(self):
        return f"{self.domain} ({self.organization.name})"


class OrganizationMembership(models.Model):
    ROLE_CHOICES = (
        ("member", "Member"),
        ("admin", "Org Admin"),
    )
    STATUS_CHOICES = (
        ("active", "Active"),
        ("pending", "Pending"),
        ("revoked", "Revoked"),
    )

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="memberships")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="member")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "organization")

    def __str__(self):
        return f"{self.user.username} @ {self.organization.name} [{self.role}]"
