from django.db import models


class Gallery(models.Model):
    title = models.CharField(max_length=255)
    type = models.CharField(max_length=100, blank=True)
    status = models.BooleanField(default=True)

    def __str__(self):
        return self.title
