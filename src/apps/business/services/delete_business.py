from apps.business.exceptions import BusinessNotFoundError, UnauthorizedBusinessAccessError
from apps.business.models import Business


def delete_business(*, member, business_id: int) -> None:
    try:
        business = Business.objects.get(pk=business_id, is_deleted=False)
    except Business.DoesNotExist:
        raise BusinessNotFoundError("Business not found")

    if business.member_id != member.pk and not member.is_admin:
        raise UnauthorizedBusinessAccessError("You do not own this business")

    business.is_deleted = True
    business.save()
