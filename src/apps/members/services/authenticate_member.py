from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, make_password
from django.db.models import Q
from django.utils.crypto import get_random_string

from apps.geography.models import Area, District, SubDistrict
from apps.members.exceptions import InvalidCredentialsError, MemberDeletedError, MemberNotApprovedError, MemberNotFoundError
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.tokens import generate_member_jwt


def authenticate_member(*, creds: str, password: str, language: str) -> dict:
    model = MemberGujarati if language == "gu" else MemberEnglish
    try:
        member = model.objects.get(Q(email=creds) | Q(mobile_number=creds))
    except model.DoesNotExist:
        en_member = _authenticate_superuser(creds=creds, password=password)
        if en_member is None:
            raise MemberNotFoundError("Please sign up before signing in")
        token = generate_member_jwt(en_member)
        return {"token": token, "is_admin": en_member.is_admin, "member_id": en_member.pk}

    if member.is_deleted:
        raise MemberDeletedError("This account has been deleted")

    if not check_password(password, member.password):
        raise InvalidCredentialsError("Invalid credentials")

    if not member.is_approved:
        raise MemberNotApprovedError("Member not approved by admin")

    en_member = member.member if language == "gu" else member
    token = generate_member_jwt(en_member)

    return {"token": token, "is_admin": en_member.is_admin, "member_id": en_member.pk}


def _authenticate_superuser(*, creds: str, password: str) -> MemberEnglish | None:
    django_user_model = get_user_model()
    try:
        user = django_user_model.objects.get(Q(username=creds) | Q(email=creds), is_superuser=True, is_active=True)
    except django_user_model.DoesNotExist:
        return None

    if not user.check_password(password):
        return None

    district = District.objects.first()
    sub_district = SubDistrict.objects.filter(district=district).first()
    area = Area.objects.filter(sub_district=sub_district).first()

    en_member, created = MemberEnglish.objects.get_or_create(
        email=f"superuser-{user.pk}@internal",
        defaults={
            "name": user.get_full_name() or user.username,
            "father_name": "",
            "district": district,
            "sub_district": sub_district,
            "area": area,
            "mobile_number": f"superuser-{user.pk}",
            "resident_address": "",
            "password": make_password(get_random_string(32)),
            "is_approved": True,
            "is_admin": True,
        },
    )
    if not created and not (en_member.is_admin and en_member.is_approved):
        en_member.is_admin = True
        en_member.is_approved = True
        en_member.save(update_fields=["is_admin", "is_approved"])

    return en_member
