from django.db import models


class FunctionSchedule(models.Model):
    title = models.CharField(max_length=255)
    date = models.DateField()
    description = models.CharField(max_length=254, blank=True)
    display_no = models.CharField(max_length=254)

    def __str__(self):
        return f"{self.title} on {self.date}"
