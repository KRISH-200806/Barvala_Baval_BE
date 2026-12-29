from apps.members.models import MemberGujarati


def delete_member(*, member) -> None:
    member.is_deleted = True
    member.save()

    gu_member = MemberGujarati.objects.filter(member=member).first()
    if gu_member:
        gu_member.is_deleted = True
        gu_member.save()
