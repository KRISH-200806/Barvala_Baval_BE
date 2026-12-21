from django.db import models


class GalleryImage(models.Model):
    gallery = models.ForeignKey("events.Gallery", related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="gallery_images/")

    def __str__(self):
        return f"Image for {self.gallery.title}"
