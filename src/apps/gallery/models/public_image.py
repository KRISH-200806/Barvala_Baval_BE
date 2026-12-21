from django.db import models


class PublicImage(models.Model):
    folder = models.ForeignKey("gallery.PublicFolder", on_delete=models.CASCADE)
    image_id = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=100)
    image_url = models.CharField(max_length=350)

    def __str__(self):
        return self.name
