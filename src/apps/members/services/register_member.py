import logging

from django.contrib.auth.hashers import make_password

from apps.geography.models import Area, District, SubDistrict
from apps.geography.utils import resolve_geography
from apps.members.exceptions import MemberAlreadyExistsError, MobileNumberAlreadyRegisteredError
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.services.strip_default_surname import strip_default_surname
from main.notifications import send_notification

logger = logging.getLogger(__name__)


def register_member(
    *,
    name: str,
    guj_name: str,
    father_name: str | None = None,
    guj_father_name: str | None = None,
    district_id: str,
    sub_district_id: str,
    area_id: str,
    mobile_number: str = "",
    email: str,
    password: str,
    gender: str | None = None,
    date_of_birth: str | None = None,
    onesignal_id: str = "",
) -> MemberEnglish:
    name = strip_default_surname(name)
    father_name = father_name or ""
    guj_father_name = guj_father_name or ""
    if father_name:
        father_name = strip_default_surname(father_name)
    guj_name = strip_default_surname(guj_name, is_gujarati=True)
    if guj_father_name:
        guj_father_name = strip_default_surname(guj_father_name, is_gujarati=True)

    existing_en = MemberEnglish.objects.filter(email=email).first()
    existing_gu = MemberGujarati.objects.filter(email=email).first()

    if existing_en and not existing_en.is_deleted:
        if not existing_en.is_approved and existing_en.mobile_number == mobile_number:
            return existing_en
        raise MemberAlreadyExistsError("A member with this email already exists")

    if existing_gu and not existing_gu.is_deleted:
        raise MemberAlreadyExistsError("A member with this email already exists")

    if existing_en and existing_en.is_deleted:
        MemberGujarati.objects.filter(member_id=existing_en.pk).delete()
        existing_en.delete()
    elif existing_gu and existing_gu.is_deleted:
        existing_gu.delete()

    if (
        mobile_number
        and (
            MemberEnglish.objects.filter(mobile_number=mobile_number, is_deleted=False).exists()
            or MemberGujarati.objects.filter(mobile_number=mobile_number, is_deleted=False).exists()
        )
    ):
        raise MobileNumberAlreadyRegisteredError("Mobile number already registered")

    district = resolve_geography(District, district_id)
    if not district:
        raise District.DoesNotExist("District matching query does not exist.")
    sub_district = resolve_geography(SubDistrict, sub_district_id, district=district)
    if not sub_district:
        raise SubDistrict.DoesNotExist("SubDistrict matching query does not exist.")
    area = resolve_geography(Area, area_id, sub_district=sub_district)
    if not area:
        raise Area.DoesNotExist("Area matching query does not exist.")

    en_member = MemberEnglish.objects.create(
        name=name,
        father_name=father_name,
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile_number,
        email=email,
        password=make_password(password),
        gender=gender,
        date_of_birth=date_of_birth,
        onesignal_player=onesignal_id,
    )

    MemberGujarati.objects.create(
        member=en_member,
        name=guj_name,
        father_name=guj_father_name,
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile_number,
        email=email,
        password=make_password(password),
        gender=gender,
        date_of_birth=date_of_birth,
    )

    _notify_admins_of_registration(name)

    return en_member


def _notify_admins_of_registration(name: str) -> None:
    try:
        admin_player_ids = list(
            MemberEnglish.objects.filter(is_admin=True, is_deleted=False)
            .exclude(onesignal_player__isnull=True)
            .exclude(onesignal_player="")
            .values_list("onesignal_player", flat=True)
        )
        if admin_player_ids:
            send_notification(
                message=f"New member '{name}' has registered.",
                heading="New Member Registration",
                player_ids=admin_player_ids,
            )
    except Exception:
        logger.exception("Failed to notify admins of new registration")
