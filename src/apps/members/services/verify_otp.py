from apps.members.exceptions import InvalidOTPError
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.tokens import generate_member_jwt


def verify_otp(*, email: str, otp: str) -> dict:
    en_member = MemberEnglish.objects.filter(email=email).first()
    gu_member = MemberGujarati.objects.filter(email=email).first()

    matched = (en_member and en_member.otp == otp) or (gu_member and gu_member.otp == otp)
    if not matched:
        raise InvalidOTPError("Invalid OTP")

    if en_member:
        en_member.otp = ""
        en_member.save()
    if gu_member:
        gu_member.otp = ""
        gu_member.save()

    canonical_member = en_member or gu_member.member
    token = generate_member_jwt(canonical_member)

    return {"token": token, "member_id": canonical_member.pk}
