from django.contrib.auth.hashers import make_password

from apps.members.models import MemberGujarati


def reset_member_password(*, member, new_password: str) -> None:
    hashed = make_password(new_password)

    member.password = hashed
    member.save()

    gu_member = MemberGujarati.objects.filter(member=member).first()
    if gu_member:
        gu_member.password = hashed
        gu_member.save()
