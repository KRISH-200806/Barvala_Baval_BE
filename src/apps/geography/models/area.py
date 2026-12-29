from django.db import models


class Area(models.Model):
    name = models.CharField(max_length=255)
    sub_district = models.ForeignKey("geography.SubDistrict", on_delete=models.CASCADE, related_name="areas")

    def __str__(self):
        return self.name
