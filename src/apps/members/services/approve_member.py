import logging

from apps.members.exceptions import MemberNotFoundError
from apps.members.models import MemberEnglish, MemberGujarati
from main.cache import invalidate_cache_keys
from main.notifications import send_notification

logger = logging.getLogger(__name__)


def approve_member(*, member_id: int, is_approved: bool, language: str) -> None:
    try:
        en_member = MemberEnglish.objects.get(pk=member_id)
    except MemberEnglish.DoesNotExist:
        raise MemberNotFoundError("Member does not exist")

    if en_member.is_approved == is_approved and (is_approved or en_member.is_deleted):
        return

    en_member.is_approved = is_approved
    if not is_approved:
        en_member.is_deleted = True
    en_member.save()

    gu_member = MemberGujarati.objects.get(member=en_member)
    gu_member.is_approved = is_approved
    if not is_approved:
        gu_member.is_deleted = True
    gu_member.save()

    invalidate_cache_keys("members:unique_locations:en", "members:unique_locations:gu")

    if en_member.onesignal_player:
        _notify_member_approval_status(en_member, gu_member, is_approved, language)


def _notify_member_approval_status(en_member, gu_member, is_approved: bool, language: str) -> None:
    try:
        player_id = en_member.onesignal_player
        if not player_id:
            return

        if language == "gu":
            if is_approved:
                heading = "એકાઉન્ટ મંજૂર થયું"
                message = f"અભિનંદન {gu_member.name}! તમારું એકાઉન્ટ એડમિન દ્વારા મંજૂર કરવામાં આવ્યું છે."
            else:
                heading = "એકાઉન્ટ સ્ટેટસ અપડેટ"
                message = f"નમસ્તે {gu_member.name}, તમારું એકાઉન્ટ સ્ટેટસ એડમિન દ્વારા અપડેટ કરવામાં આવ્યું છે."
        else:
            if is_approved:
                heading = "Account Approved"
                message = f"Congratulations {en_member.name}! Your account has been approved by admin."
            else:
                heading = "Account Status Updated"
                message = f"Hello {en_member.name}, your account status has been updated by admin."

        send_notification(message=message, heading=heading, player_ids=[player_id])
    except Exception:
        logger.exception("Failed to notify member of approval status change")
