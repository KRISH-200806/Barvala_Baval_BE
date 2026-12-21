from django.db import models


class Announcements(models.Model):
    title = models.CharField(max_length=255)
    date = models.DateField()
    image = models.FileField(upload_to="announcements/", blank=True, null=True)
    show_result_button = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)

    def __str__(self):
        return self.title
