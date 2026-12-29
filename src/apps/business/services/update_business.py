from apps.business.exceptions import BusinessNotFoundError, UnauthorizedBusinessAccessError
from apps.business.models import Business


def update_business(
    *,
    member,
    business_id: int,
    name: str | None = None,
    address: str | None = None,
    phone: str | None = None,
    whatsapp: str | None = None,
    category_id: int | None = None,
    sub_category_id: int | None = None,
    banner=None,
) -> Business:
    try:
        business = Business.objects.get(pk=business_id, is_deleted=False)
    except Business.DoesNotExist:
        raise BusinessNotFoundError("Business not found")

    if business.member_id != member.pk:
        raise UnauthorizedBusinessAccessError("You do not own this business")

    if name:
        business.business_name = name
    if address:
        business.business_address = address
    if phone:
        business.phone_number = phone
    if whatsapp:
        business.whatsapp_number = whatsapp
    if category_id:
        business.business_type_id = category_id
    if sub_category_id:
        business.business_sub_category_id = sub_category_id
    if banner:
        business.business_banner = banner

    business.approval_status = Business.ApprovalStatus.PENDING
    business.admin_note = ""
    business.save()

    return business
