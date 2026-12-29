from django.db import models


class MemberGujarati(models.Model):
    member = models.ForeignKey("members.MemberEnglish", on_delete=models.CASCADE, related_name="gujarati_record")
    name = models.CharField(max_length=255)
    father_name = models.CharField(max_length=255, blank=True, default="")
    surname = models.CharField(max_length=255, blank=True, default="")
    district = models.ForeignKey("geography.District", on_delete=models.CASCADE, related_name="gujarati_members")
    sub_district = models.ForeignKey(
        "geography.SubDistrict", on_delete=models.CASCADE, related_name="gujarati_members"
    )
    area = models.ForeignKey("geography.Area", on_delete=models.CASCADE, related_name="gujarati_members")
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

    class Meta:
        indexes = [
            models.Index(fields=["is_deleted", "is_approved"], name="member_gu_del_appr_idx"),
            models.Index(fields=["email"], name="member_gu_email_idx"),
            models.Index(fields=["mobile_number"], name="member_gu_mobile_idx"),
            models.Index(fields=["name"], name="member_gu_name_idx"),
        ]

    def __str__(self):
        return f"{self.name} {self.father_name}"
