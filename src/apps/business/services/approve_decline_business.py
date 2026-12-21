import logging

from apps.business.exceptions import BusinessNotFoundError
from apps.business.models import Business
from main.notifications import send_notification

logger = logging.getLogger(__name__)


def approve_decline_business(*, business_id: int, approve: bool, note: str = "") -> Business:
    try:
        business = Business.objects.get(id=business_id)
    except Business.DoesNotExist:
        raise BusinessNotFoundError("Business not found")

    target_status = Business.ApprovalStatus.APPROVED if approve else Business.ApprovalStatus.DECLINED
    if business.approval_status == target_status and (business.admin_note or "") == (note or ""):
        return business

    business.approval_status = target_status
    business.admin_note = note
    business.save()

    _notify_member(business, approve)

    return business


def _notify_member(business: Business, approve: bool) -> None:
    try:
        member = business.member
        player_id = member.onesignal_player if member else None

        if not member or not player_id:
            return

        if approve:
            heading, message = "Business Approved", f"Your business {business.business_name} has been approved."
        else:
            heading, message = "Business Declined", f"Your business {business.business_name} has been declined."

        send_notification(message=message, heading=heading, player_ids=[player_id])
    except Exception:
        logger.exception("Failed to notify member of business approval decision")
