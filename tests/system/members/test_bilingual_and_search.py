import pytest
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.geography.models import Area, District, SubDistrict
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.tokens import generate_member_jwt


def _make_member(
    district,
    sub_district,
    area,
    *,
    name,
    guj_name,
    father_name="Kishorbhai",
    guj_father_name="કિશોરભાઈ",
    surname="Patel",
    guj_surname="પટેલ",
    email,
    mobile,
    is_approved=True,
    is_admin=False,
):
    en = MemberEnglish.objects.create(
        name=name,
        father_name=father_name,
        surname=surname,
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile,
        email=email,
        password="hashedpassword123",
        is_approved=is_approved,
        is_admin=is_admin,
    )
    gu = MemberGujarati.objects.create(
        member=en,
        name=guj_name,
        father_name=guj_father_name,
        surname=guj_surname,
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile,
        email=email,
        password="hashedpassword123",
        is_approved=is_approved,
        is_admin=is_admin,
    )
    return en, gu


@pytest.mark.django_db
def test_bilingual_fields_and_accept_language_across_member_endpoints():
    district = District.objects.create(name="Amreli")
    sub_district = SubDistrict.objects.create(name="Kunkavav Vadia", district=district)
    area = Area.objects.create(name="Barvala Baval", sub_district=sub_district)

    admin_en, _ = _make_member(
        district,
        sub_district,
        area,
        name="Admin",
        guj_name="એડમિન",
        email="admin@example.com",
        mobile="9000000001",
        is_admin=True,
    )
    target_en, target_gu = _make_member(
        district,
        sub_district,
        area,
        name="Ramesh",
        guj_name="રમેશ",
        father_name="Kishorbhai",
        guj_father_name="કિશોરભાઈ",
        surname="Bhuva",
        guj_surname="ભુવા",
        email="ramesh@example.com",
        mobile="9876543210",
    )
    _make_member(
        district,
        sub_district,
        area,
        name="Pending",
        guj_name="પેન્ડિંગ",
        email="pending@example.com",
        mobile="9000000002",
        is_approved=False,
    )

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(admin_en)}")

    # 1. /api/members/ returns bilingual guj_* fields + Accept-Language localization
    res_en = client.get(reverse("members:list-members"), HTTP_ACCEPT_LANGUAGE="en")
    assert res_en.status_code == status.HTTP_200_OK
    item_en = next(u for u in res_en.data["results"]["users_data"] if u["id"] == target_en.id)
    assert item_en["name"] == "Ramesh Kishorbhai Bhuva"
    assert item_en["father_name"] == "Kishorbhai"
    assert item_en["surname"] == "Bhuva"
    assert item_en["guj_name"] == "રમેશ"
    assert item_en["guj_father_name"] == "કિશોરભાઈ"
    assert item_en["guj_surname"] == "ભુવા"
    assert item_en["guj_village"] == "Barvala Baval"

    res_gu = client.get(reverse("members:list-members"), HTTP_ACCEPT_LANGUAGE="gu-IN,gu;q=0.9")
    assert res_gu.status_code == status.HTTP_200_OK
    item_gu = next(u for u in res_gu.data["results"]["users_data"] if u["id"] == target_gu.id)
    assert item_gu["name"] == "રમેશ કિશોરભાઈ ભુવા"
    assert item_gu["guj_name"] == "રમેશ"

    # 2. /api/members/<id>/ returns guj_* fields and supports Accept-Language: gu
    detail_en = client.get(reverse("members:member-by-id", kwargs={"id": target_en.id}), HTTP_ACCEPT_LANGUAGE="en")
    assert detail_en.status_code == status.HTTP_200_OK
    ud = detail_en.data["user_data"]
    assert ud["name"] == "Ramesh"
    assert ud["guj_name"] == "રમેશ"
    assert ud["guj_father_name"] == "કિશોરભાઈ"
    assert ud["guj_surname"] == "ભુવા"
    assert ud["guj_village"] == "Barvala Baval"

    detail_gu = client.get(reverse("members:member-by-id", kwargs={"id": target_en.id}), HTTP_ACCEPT_LANGUAGE="gu")
    assert detail_gu.status_code == status.HTTP_200_OK
    assert detail_gu.data["user_data"]["name"] == "રમેશ"
    assert detail_gu.data["user_data"]["surname"] == "ભુવા"

    # 3. /api/members/profile/ returns bilingual fields and honors Accept-Language: gu
    prof_en = client.get(reverse("members:my-profile"), HTTP_ACCEPT_LANGUAGE="en")
    assert prof_en.status_code == status.HTTP_200_OK
    assert prof_en.data["member_data"]["name"] == "Admin"
    assert prof_en.data["member_data"]["guj_name"] == "એડમિન"
    assert prof_en.data["member_data"]["guj_village"] == "Barvala Baval"

    prof_gu = client.get(reverse("members:my-profile"), HTTP_ACCEPT_LANGUAGE="gu")
    assert prof_gu.status_code == status.HTTP_200_OK
    assert prof_gu.data["member_data"]["name"] == "એડમિન"
    assert prof_gu.data["member_data"]["guj_name"] == "એડમિન"

    # 4. /api/members/pending-approvals/ returns bilingual guj_* fields
    pend_res = client.get(reverse("members:pending-approvals"), HTTP_ACCEPT_LANGUAGE="en")
    assert pend_res.status_code == status.HTTP_200_OK
    pend_item = pend_res.data["results"]["users"][0]
    assert pend_item["name"] == "Pending"
    assert pend_item["guj_name"] == "પેન્ડિંગ"
    assert pend_item["guj_father_name"] == "કિશોરભાઈ"
    assert pend_item["guj_surname"] == "પટેલ"
    assert pend_item["guj_village"] == "Barvala Baval"


@pytest.mark.django_db
def test_member_name_query_matches_bilingual_fields_and_phone_and_pagination_is_stable():
    district = District.objects.create(name="Amreli")
    sub_district = SubDistrict.objects.create(name="Kunkavav Vadia", district=district)
    area = Area.objects.create(name="Barvala Baval", sub_district=sub_district)

    viewer, _ = _make_member(
        district,
        sub_district,
        area,
        name="Viewer",
        guj_name="વ્યુઅર",
        surname="Shah",
        guj_surname="શાહ",
        email="viewer@example.com",
        mobile="9000000099",
    )
    target, _ = _make_member(
        district,
        sub_district,
        area,
        name="Mahesh",
        guj_name="મહેશ",
        father_name="Govindbhai",
        guj_father_name="ગોવિંદભાઈ",
        surname="Savaliya",
        guj_surname="સાવલિયા",
        email="mahesh@example.com",
        mobile="9876501234",
    )

    # Create extra members for multi-page ordering check
    for i in range(5):
        _make_member(
            district,
            sub_district,
            area,
            name=f"Extra{i}",
            guj_name=f"એક્સ્ટ્રા{i}",
            surname="Desai",
            guj_surname="દેસાઈ",
            email=f"extra{i}@example.com",
            mobile=f"91111110{i:02d}",
        )

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(viewer)}")
    url = reverse("members:list-members")

    for query in ("Mahesh", "મહેશ", "Govindbhai", "ગોવિંદભાઈ", "Savaliya", "સાવલિયા", "9876501234"):
        res = client.get(url, {"name": query})
        assert res.status_code == status.HTTP_200_OK
        assert res.data["count"] == 1
        assert res.data["results"]["users_data"][0]["id"] == target.id

    res_surname = client.get(url, {"surname": "સાવલિયા"})
    assert res_surname.status_code == status.HTTP_200_OK
    assert res_surname.data["count"] == 1
    assert res_surname.data["results"]["users_data"][0]["id"] == target.id

    p1 = client.get(url, {"page": 1, "page_size": 3})
    p2 = client.get(url, {"page": 2, "page_size": 3})
    p3 = client.get(url, {"page": 3, "page_size": 3})
    all_ids = (
        [u["id"] for u in p1.data["results"]["users_data"]]
        + [u["id"] for u in p2.data["results"]["users_data"]]
        + [u["id"] for u in p3.data["results"]["users_data"]]
    )
    assert len(all_ids) == len(set(all_ids)) == 7


@pytest.mark.django_db
@override_settings(ALLOWED_VILLAGE_NAME="Barvala Baval")
def test_optional_single_village_restriction():
    d1 = District.objects.create(name="Amreli")
    d2 = District.objects.create(name="Rajkot")
    sd1 = SubDistrict.objects.create(name="Kunkavav Vadia", district=d1)
    sd2 = SubDistrict.objects.create(name="Jetpur", district=d2)
    a1 = Area.objects.create(name="Barvala Baval", sub_district=sd1)
    a2 = Area.objects.create(name="Jetpur City", sub_district=sd2)

    client = APIClient()
    dist_res = client.get(reverse("geography:list-districts"))
    assert dist_res.status_code == status.HTTP_200_OK
    assert [d["district_name"] for d in dist_res.data["data"]] == ["Amreli"]

    area_res = client.get(reverse("geography:list-areas"))
    assert area_res.status_code == status.HTTP_200_OK
    assert [a["village_name"] for a in area_res.data["data"]] == ["Barvala Baval"]

    bad_reg = client.post(
        reverse("members:register"),
        data={
            "name": "Other",
            "guj_name": "અન્ય",
            "district": str(d2.id),
            "sub_district": str(sd2.id),
            "village": str(a2.id),
            "mobile": "9888877777",
            "email": "other@example.com",
            "password": "strongpassword123",
        },
        format="json",
    )
    assert bad_reg.status_code == status.HTTP_400_BAD_REQUEST

    ok_reg = client.post(
        reverse("members:register"),
        data={
            "name": "Defaulted",
            "guj_name": "ડિફોલ્ટ",
            "mobile": "9888866666",
            "email": "defaulted@example.com",
            "password": "strongpassword123",
        },
        format="json",
    )
    assert ok_reg.status_code == status.HTTP_200_OK
    created = MemberEnglish.objects.get(email="defaulted@example.com")
    assert created.area_id == a1.id
