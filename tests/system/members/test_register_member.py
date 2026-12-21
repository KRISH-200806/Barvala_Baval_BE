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
        "district": district.id,
        "sub_district": sub_district.id,
        "village": area.id,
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
        "district": district.id,
        "sub_district": sub_district.id,
        "village": area.id,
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
    assert member_en.gender == "Female"
    assert member_gu.gender == "Female"