from django.db import models


class UserResult(models.Model):
    user = models.ForeignKey("members.MemberEnglish", on_delete=models.CASCADE, related_name="results")
    snehmilan_year = models.ForeignKey("gallery.SnehmilanYear", on_delete=models.CASCADE, related_name="results")
    std = models.ForeignKey(
        "results.StudentStandard", on_delete=models.CASCADE, related_name="results", null=True, blank=True
    )
    name = models.CharField(max_length=550, null=True, blank=True)
    file = models.FileField(upload_to="results/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name or f"Result #{self.pk}"
