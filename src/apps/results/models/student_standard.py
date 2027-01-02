from django.db import models


class StudentStandard(models.Model):
    standard = models.CharField(max_length=255, null=True, blank=True)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["is_active"], name="std_active_idx"),
        ]

    def __str__(self):
        return self.standard or ""
