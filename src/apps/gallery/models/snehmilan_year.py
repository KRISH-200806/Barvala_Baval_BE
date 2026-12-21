from django.db import models


class SnehmilanYear(models.Model):
    year = models.CharField(max_length=250)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.year
