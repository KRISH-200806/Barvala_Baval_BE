from django.db import models


class Business(models.Model):
    class ApprovalStatus(models.TextChoices):
        PENDING = "0", "Pending"
        APPROVED = "1", "Approved"
        DECLINED = "2", "Declined"

    member = models.ForeignKey("members.MemberEnglish", on_delete=models.CASCADE, related_name="businesses")
    member_guj = models.ForeignKey(
        "members.MemberGujarati", on_delete=models.CASCADE, related_name="businesses_gujarati"
    )
    business_type = models.ForeignKey("business.MainCategory", on_delete=models.CASCADE, related_name="businesses")
    business_sub_category = models.ForeignKey(
        "business.SubCategory", on_delete=models.CASCADE, related_name="businesses"
    )
    business_name = models.CharField(max_length=250)
    business_address = models.TextField(blank=True)
    status = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=15, blank=True)
    whatsapp_number = models.CharField(max_length=15, blank=True)
    business_banner = models.FileField(upload_to="banners/", null=True, blank=True)
    approval_status = models.CharField(max_length=1, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING)
    admin_note = models.TextField(blank=True, null=True, default="")

    class Meta:
        indexes = [
            models.Index(fields=["is_deleted", "approval_status"], name="business_del_status_idx"),
            models.Index(
                fields=["is_deleted", "status", "approval_status", "business_sub_category"],
                name="biz_active_subcat_idx",
            ),
            models.Index(
                fields=["is_deleted", "status", "approval_status", "business_type"],
                name="biz_active_cat_idx",
            ),
            models.Index(fields=["business_name"], name="business_name_idx"),
        ]

    def __str__(self):
        return self.business_name
