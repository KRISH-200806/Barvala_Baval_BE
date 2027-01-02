import logging

from django.contrib.auth.hashers import make_password

from apps.geography.models import Area, District, SubDistrict
from apps.geography.utils import get_allowed_village_name, resolve_geography
from apps.members.exceptions import MemberAlreadyExistsError, MobileNumberAlreadyRegisteredError
from apps.members.models import MemberEnglish, MemberGujarati
from main.notifications import send_notification

logger = logging.getLogger(__name__)


def _resolve_registration_location(
    *,
    district_id: str | None,
    sub_district_id: str | None,
    area_id: str | None,
) -> tuple[District, SubDistrict, Area]:
    """Resolve registration geography and enforce optional ALLOWED_VILLAGE_NAME restriction."""
    allowed_village = get_allowed_village_name()
    if allowed_village and not district_id and not sub_district_id:
        area = (
            resolve_geography(Area, area_id)
            if area_id
            else Area.objects.select_related("sub_district", "sub_district__district")
            .filter(name__iexact=allowed_village)
            .first()
        )
        if not area:
            raise Area.DoesNotExist(f"Default village '{allowed_village}' not found.")
        if area.name.strip().lower() != allowed_village.lower():
            raise Area.DoesNotExist(f"Only {allowed_village} village registration is allowed.")
        return area.sub_district.district, area.sub_district, area

    district = resolve_geography(District, district_id)
    if not district:
        raise District.DoesNotExist("District matching query does not exist.")
    sub_district = resolve_geography(SubDistrict, sub_district_id, district=district)
    if not sub_district:
        raise SubDistrict.DoesNotExist("SubDistrict matching query does not exist.")
    area = resolve_geography(Area, area_id, sub_district=sub_district)
    if not area:
        raise Area.DoesNotExist("Area matching query does not exist.")
    if allowed_village and area.name.strip().lower() != allowed_village.lower():
        raise Area.DoesNotExist(f"Only {allowed_village} village registration is allowed.")
    return district, sub_district, area


def register_member(
    *,
    name: str,
    guj_name: str,
    father_name: str | None = None,
    guj_father_name: str | None = None,
    surname: str | None = None,
    guj_surname: str | None = None,
    district_id: str | None = None,
    sub_district_id: str | None = None,
    area_id: str | None = None,
    mobile_number: str = "",
    email: str,
    password: str,
    gender: str | None = None,
    date_of_birth: str | None = None,
    onesignal_id: str = "",
) -> MemberEnglish:
    father_name = (father_name or "").strip()
    guj_father_name = (guj_father_name or "").strip()
    surname = (surname or "").strip()
    guj_surname = (guj_surname or "").strip()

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

    district, sub_district, area = _resolve_registration_location(
        district_id=district_id,
        sub_district_id=sub_district_id,
        area_id=area_id,
    )

    en_member = MemberEnglish.objects.create(
        name=name,
        father_name=father_name,
        surname=surname,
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
        surname=guj_surname,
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
