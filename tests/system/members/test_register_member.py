import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.geography.models import Area, District, SubDistrict
from apps.members.models import MemberEnglish, MemberGujarati


@pytest.mark.django_db
def test_register_member_with_optional_fields_missing():
    client = APIClient()

    # Setup geography
    district = District.objects.create(name="Rajkot")
    sub_district = SubDistrict.objects.create(name="Jetpur", district=district)
    area = Area.objects.create(name="Jetpur City", sub_district=sub_district)

    # Register member without father_name, guj_father_name, and gender
    register_url = reverse("members:register")
    payload = {
        "name": "Rajesh",
        "guj_name": "રાજેશ",
        "district": str(district.id),
        "sub_district": str(sub_district.id),
        "village": str(area.id),
        "mobile": "9999988888",
        "email": "rajesh@example.com",
        "password": "strongpassword123",
    }

    response = client.post(register_url, data=payload, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] is True

    # Verify database values
    member_en = MemberEnglish.objects.get(email="rajesh@example.com")
    member_gu = MemberGujarati.objects.get(email="rajesh@example.com")

    assert member_en.father_name == ""
    assert member_gu.father_name == ""
    assert member_en.surname == ""
    assert member_gu.surname == ""
    assert member_en.gender is None
    assert member_gu.gender is None


@pytest.mark.django_db
def test_register_member_with_optional_fields_provided():
    client = APIClient()

    # Setup geography
    district = District.objects.create(name="Rajkot")
    sub_district = SubDistrict.objects.create(name="Jetpur", district=district)
    area = Area.objects.create(name="Jetpur City", sub_district=sub_district)

    # Register member with father_name, guj_father_name, and gender
    register_url = reverse("members:register")
    payload = {
        "name": "Rajesh",
        "guj_name": "રાજેશ",
        "father_name": "Kishorbhai",
        "guj_father_name": "કિશોરભાઈ",
        "surname": "Patel",
        "guj_surname": "પટેલ",
        "district": str(district.id),
        "sub_district": str(sub_district.id),
        "village": str(area.id),
        "mobile": "9999977777",
        "email": "rajesh2@example.com",
        "password": "strongpassword123",
        "gender": "Female",
    }

    response = client.post(register_url, data=payload, format="json")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] is True

    # Verify database values
    member_en = MemberEnglish.objects.get(email="rajesh2@example.com")
    member_gu = MemberGujarati.objects.get(email="rajesh2@example.com")

    assert member_en.father_name == "Kishorbhai"
    assert member_gu.father_name == "કિશોરભાઈ"
    assert member_en.surname == "Patel"
    assert member_gu.surname == "પટેલ"
    assert member_en.gender == "Female"
    assert member_gu.gender == "Female"


@pytest.mark.django_db
def test_geography_and_register_support_legacy_integer_ids():
    client = APIClient()

    d1 = District.objects.create(name="Ahmadabad")
    d2 = District.objects.create(name="Amreli")
    sd1 = SubDistrict.objects.create(name="Ahmadabad City", district=d1)
    sd2 = SubDistrict.objects.create(name="Kunkavav Vadia", district=d2)
    Area.objects.create(name="Ahmadabad", sub_district=sd1)
    a2 = Area.objects.create(name="Barvala Baval", sub_district=sd2)

    sub_resp = client.get(reverse("geography:list-sub-districts"), {"type": "2", "district_id": "2"})
    assert sub_resp.status_code == status.HTTP_200_OK
    assert sub_resp.data["data"][0]["sub_district_name"] == "Kunkavav Vadia"

    reg_resp = client.post(
        reverse("members:register"),
        data={
            "name": "Legacy",
            "guj_name": "લેગસી",
            "district": 2,
            "sub_district": 2,
            "village": 2,
            "mobile": "9999955555",
            "email": "legacy@example.com",
            "password": "strongpassword123",
        },
        format="json",
    )
    assert reg_resp.status_code == status.HTTP_200_OK
    member_en = MemberEnglish.objects.get(email="legacy@example.com")
    assert member_en.district_id == d2.id
    assert member_en.sub_district_id == sd2.id
    assert member_en.area_id == a2.id