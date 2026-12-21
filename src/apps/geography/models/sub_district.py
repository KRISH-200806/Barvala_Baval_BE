from django.db import models


class SubDistrict(models.Model):
    name = models.CharField(max_length=255)
    district = models.ForeignKey("geography.District", on_delete=models.CASCADE, related_name="subdistricts")

    def __str__(self):
        return self.name
