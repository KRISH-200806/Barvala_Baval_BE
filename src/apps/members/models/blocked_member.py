from django.core.exceptions import ValidationError
from django.db import models


class BlockedMember(models.Model):
    blocker = models.ForeignKey(
        "members.MemberEnglish",
        on_delete=models.CASCADE,
        related_name="blocking_relations",
    )
    blocked = models.ForeignKey(
        "members.MemberEnglish",
        on_delete=models.CASCADE,
        related_name="blocked_by_relations",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("blocker", "blocked")

    def clean(self):
        if self.blocker_id and self.blocked_id and self.blocker_id == self.blocked_id:
            raise ValidationError("You cannot block yourself.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.blocker} blocked {self.blocked}"
