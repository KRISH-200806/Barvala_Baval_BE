from apps.members.exceptions import CannotBlockAdminError, CannotBlockAsAdminError, CannotBlockSelfError, MemberNotFoundError
from apps.members.models import BlockedMember, MemberEnglish


def block_member(*, blocker: MemberEnglish, blocked_id: str | int):
    if str(blocker.id) == str(blocked_id):
        raise CannotBlockSelfError("You cannot block yourself.")

    if blocker.is_admin:
        raise CannotBlockAsAdminError("You cannot block as admin.")

    try:
        blocked = MemberEnglish.objects.get(id=blocked_id, is_deleted=False)
    except MemberEnglish.DoesNotExist:
        raise MemberNotFoundError("Member not found.")

    if blocked.is_admin:
        raise CannotBlockAdminError("You cannot block an admin.")

    BlockedMember.objects.get_or_create(blocker=blocker, blocked=blocked)



def unblock_member(*, blocker: MemberEnglish, blocked_id: str | int):
    if str(blocker.id) == str(blocked_id):
        raise CannotBlockSelfError("You cannot unblock yourself.")

    if blocker.is_admin:
        raise CannotBlockAsAdminError("You cannot unblock as admin.")

    try:
        blocked = MemberEnglish.objects.get(id=blocked_id, is_deleted=False)
    except MemberEnglish.DoesNotExist:
        raise MemberNotFoundError("Member not found.")

    BlockedMember.objects.filter(blocker=blocker, blocked=blocked).delete()

