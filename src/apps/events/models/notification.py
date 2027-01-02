from django.db import models


class Notification(models.Model):
    mobile_number = models.CharField(max_length=100)
    message = models.CharField(max_length=300)
    date = models.DateField()
    status = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=["status", "-date"], name="notif_status_date_idx"),
        ]

    def __str__(self):
        return self.message
