from django.db import models


class BetaVersion(models.Model):
    PLATFORM_CHOICES = (
        ("android", "Android"),
        ("ios", "iOS"),
    )

    platform = models.CharField(max_length=10, choices=PLATFORM_CHOICES, default="android", unique=True)
    version_number = models.CharField(max_length=50, default="1.0.0")
    is_mandatory = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    def __str__(self):
        return f"{self.get_platform_display()} - v{self.version_number}"

