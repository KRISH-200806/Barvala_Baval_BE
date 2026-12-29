from django.db import models


class BusinessReport(models.Model):
    class ReportStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    business = models.ForeignKey(
        "business.Business", on_delete=models.CASCADE, related_name="reports"
    )
    reporter = models.ForeignKey(
        "members.MemberEnglish", on_delete=models.CASCADE, related_name="reported_businesses"
    )
    reason = models.TextField()
    status = models.CharField(
        max_length=20, choices=ReportStatus.choices, default=ReportStatus.PENDING
    )
    rejection_reason = models.TextField(blank=True, null=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("business", "reporter")

    def __str__(self):
        return f"Report on {self.business.business_name} by {self.reporter}"
