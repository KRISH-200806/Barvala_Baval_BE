import logging

from apps.business.models import Business
from apps.members.models import MemberEnglish, MemberGujarati
from main.notifications import send_notification

logger = logging.getLogger(__name__)


def create_business(
    *, member, category_id: int, sub_category_id: int, name: str, address: str, whatsapp: str, phone: str, banner=None
) -> Business:
    member_guj = MemberGujarati.objects.get(member=member)

    business = Business.objects.create(
        member=member,
        member_guj=member_guj,
        business_type_id=category_id,
        business_sub_category_id=sub_category_id,
        business_name=name,
        business_address=address,
        whatsapp_number=whatsapp,
        phone_number=phone,
        business_banner=banner,
        approval_status=Business.ApprovalStatus.PENDING,
    )

    _notify_admins_of_new_business(name)

    return business


def _notify_admins_of_new_business(name: str) -> None:
    try:
        admin_player_ids = list(
            MemberEnglish.objects.filter(is_admin=True, is_deleted=False)
            .exclude(onesignal_player__isnull=True)
            .exclude(onesignal_player="")
            .values_list("onesignal_player", flat=True)
        )
        if admin_player_ids:
            send_notification(
                message=f"New business {name} needs approval.",
                heading="New Business Registration",
                player_ids=admin_player_ids,
            )
    except Exception:
        logger.exception("Failed to notify admins of new business")
