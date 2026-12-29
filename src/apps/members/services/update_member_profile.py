from apps.geography.models import Area, District, SubDistrict
from apps.geography.utils import resolve_geography
from apps.members.models import MemberGujarati


def update_member_profile(
    *,
    member,
    name: str | None = None,
    guj_name: str | None = None,
    father_name: str | None = None,
    guj_father_name: str | None = None,
    surname: str | None = None,
    guj_surname: str | None = None,
    email: str | None = None,
    blood_group: str | None = None,
    resident_address: str | None = None,
    phone_number: str | None = None,
    date_of_birth: str | None = None,
    education: str | None = None,
    gender: str | None = None,
    area_id: int | None = None,
    sub_district_id: int | None = None,
    district_id: int | None = None,
    profile_image=None,
) -> None:
    gu_member = MemberGujarati.objects.filter(member=member).first()

    area = resolve_geography(Area, area_id) if area_id else None
    sub_district = resolve_geography(SubDistrict, sub_district_id) if sub_district_id else None
    district = resolve_geography(District, district_id) if district_id else None

    if gu_member:
        if guj_name:
            gu_member.name = guj_name
        if guj_father_name is not None:
            gu_member.father_name = guj_father_name or ""
        if guj_surname is not None:
            gu_member.surname = guj_surname or ""
        if email:
            gu_member.email = email
        if gender is not None:
            gu_member.gender = gender
        if blood_group:
            gu_member.blood_group = blood_group
        if resident_address:
            gu_member.resident_address = resident_address
        if phone_number:
            gu_member.mobile_number = phone_number
        if date_of_birth:
            gu_member.date_of_birth = date_of_birth
        if education:
            gu_member.education = education
        if area:
            gu_member.area = area
        if sub_district:
            gu_member.sub_district = sub_district
        if district:
            gu_member.district = district
        if profile_image:
            gu_member.profile_image = profile_image
        gu_member.save()

    if name:
        member.name = name
    if father_name is not None:
        member.father_name = father_name or ""
    if surname is not None:
        member.surname = surname or ""
    if email:
        member.email = email
    if gender is not None:
        member.gender = gender
    if blood_group:
        member.blood_group = blood_group
    if resident_address:
        member.resident_address = resident_address
    if phone_number:
        member.mobile_number = phone_number
    if date_of_birth:
        member.date_of_birth = date_of_birth
    if education:
        member.education = education
    if area:
        member.area = area
    if sub_district:
        member.sub_district = sub_district
    if district:
        member.district = district
    if profile_image:
        member.profile_image = profile_image
    member.save()
