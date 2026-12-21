from django.db import models


class PublicFolder(models.Model):
    folder_id = models.CharField(max_length=255, unique=True)
    folder_name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.folder_name
