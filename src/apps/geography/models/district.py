from django.db import models


class District(models.Model):
    name = models.CharField(max_length=255)

    class Meta:
        indexes = [
            models.Index(fields=["name"], name="geo_district_name_idx"),
        ]

    def __str__(self):
        return self.name
