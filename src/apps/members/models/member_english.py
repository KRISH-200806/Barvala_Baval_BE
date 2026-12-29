from django.db import models


class MemberEnglish(models.Model):
    name = models.CharField(max_length=255)
    father_name = models.CharField(max_length=255, blank=True, default="")
    surname = models.CharField(max_length=255, blank=True, default="")
    district = models.ForeignKey("geography.District", on_delete=models.CASCADE, related_name="english_members")
    sub_district = models.ForeignKey(
        "geography.SubDistrict", on_delete=models.CASCADE, related_name="english_members"
    )
    area = models.ForeignKey("geography.Area", on_delete=models.CASCADE, related_name="english_members")
    blood_group = models.CharField(max_length=5, blank=True, default="")
    mobile_number = models.CharField(max_length=15, blank=True, default="")
    resident_address = models.TextField(blank=True, default="")
    is_volunteer = models.BooleanField(default=False)
    email = models.CharField(max_length=150)
    password = models.CharField(max_length=255)
    date_of_birth = models.CharField(max_length=250, null=True, blank=True)
    otp = models.CharField(max_length=4, blank=True, default="")
    is_active = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    education = models.CharField(max_length=255, blank=True)
    gender = models.CharField(max_length=10, blank=True, null=True, choices=[("Male", "Male"), ("Female", "Female")])
    profile_image = models.FileField(upload_to="profile/", blank=True, null=True)
    onesignal_player = models.CharField(max_length=255, default="", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["is_deleted", "is_approved"], name="member_en_del_appr_idx"),
            models.Index(fields=["email"], name="member_en_email_idx"),
            models.Index(fields=["mobile_number"], name="member_en_mobile_idx"),
            models.Index(fields=["name"], name="member_en_name_idx"),
        ]

    @property
    def is_authenticated(self) -> bool:
        return True

    def __str__(self):
        return f"{self.name} {self.father_name}"
