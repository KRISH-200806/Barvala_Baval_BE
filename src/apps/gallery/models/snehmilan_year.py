from django.db import models


class SnehmilanYear(models.Model):
    year = models.CharField(max_length=250)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["-created_at"], name="snehmilan_year_created_idx"),
            models.Index(fields=["year"], name="snehmilan_year_idx"),
        ]

    def __str__(self):
        return self.year
