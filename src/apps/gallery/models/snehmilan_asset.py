from django.db import models


class SnehmilanAsset(models.Model):
    year = models.ForeignKey("gallery.SnehmilanYear", on_delete=models.CASCADE, related_name="assets")
    url = models.CharField(max_length=255)

    def __str__(self):
        return self.url
