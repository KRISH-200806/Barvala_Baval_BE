import random

from django.conf import settings
from django.core.mail import send_mail

from apps.members.exceptions import MemberNotFoundError
from apps.members.models import MemberEnglish, MemberGujarati


def _generate_otp() -> str:
    return "".join(random.choice("0123456789") for _ in range(4))


def request_password_reset(*, email: str) -> None:
    gu_member = MemberGujarati.objects.filter(email=email).first()
    en_member = MemberEnglish.objects.filter(email=email).first()

    if not gu_member and not en_member:
        raise MemberNotFoundError("Please sign up first")

    otp = _generate_otp()

    if gu_member:
        gu_member.otp = otp
        gu_member.save()
    if en_member:
        en_member.otp = otp
        en_member.save()

    send_mail(
        "Your OTP Code",
        f"Dear Member,\n\n"
        f"Your OTP code is: {otp}\n\n"
        f"Please use this code to reset your password.\n"
        f"Do not share this OTP with anyone.\n\n"
        f"Best regards,\n"
        f"Barvala Baval Parivar",
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )
