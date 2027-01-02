from datetime import datetime, timedelta, timezone

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.business.models import Business, MainCategory, SubCategory
from apps.geography.models import Area, District, SubDistrict
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.tokens import generate_member_jwt


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()
    yield
    cache.clear()


def _make_geo():
    district = District.objects.create(name="Rajkot")
    sub_district = SubDistrict.objects.create(name="Jetpur", district=district)
    area = Area.objects.create(name="Jetpur City", sub_district=sub_district)
    return district, sub_district, area


def _make_member(district, sub_district, area, *, email="m@example.com", mobile="9990001111", is_approved=True, is_admin=False):
    en = MemberEnglish.objects.create(
        name="Test",
        father_name="Father",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile,
        email=email,
        password="hashedpassword",
        is_approved=is_approved,
        is_admin=is_admin,
    )
    gu = MemberGujarati.objects.create(
        member=en,
        name="ટેસ્ટ",
        father_name="પિતા",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile,
        email=email,
        password="hashedpassword",
        is_approved=is_approved,
        is_admin=is_admin,
    )
    return en, gu


@pytest.mark.django_db
def test_business_list_deterministic_and_page_size_capped():
    district, sub_district, area = _make_geo()
    en, gu = _make_member(district, sub_district, area)
    cat = MainCategory.objects.create(name="Retail")
    sub = SubCategory.objects.create(main_category=cat, name="Shop")

    for i in range(60):
        Business.objects.create(
            member=en,
            member_guj=gu,
            business_type=cat,
            business_sub_category=sub,
            business_name=f"Biz {i}",
            approval_status=Business.ApprovalStatus.APPROVED,
        )

    client = APIClient()
    url = reverse("business:advertisements")

    r_cap = client.get(f"{url}?page=1&page_size=200")
    assert r_cap.status_code == status.HTTP_200_OK
    assert len(r_cap.data["results"]["advertisements"]) == 50

    p1 = client.get(f"{url}?page=1&page_size=20")
    p2 = client.get(f"{url}?page=2&page_size=20")
    ids1 = [item["id"] for item in p1.data["results"]["advertisements"]]
    ids2 = [item["id"] for item in p2.data["results"]["advertisements"]]
    assert len(set(ids1) & set(ids2)) == 0
    assert ids1 == sorted(ids1, reverse=True)


@pytest.mark.django_db
def test_admin_pending_lists_are_paginated():
    district, sub_district, area = _make_geo()
    admin_en, _ = _make_member(district, sub_district, area, email="admin@example.com", mobile="9990000001", is_admin=True)
    for i in range(25):
        _make_member(
            district, sub_district, area, email=f"p{i}@example.com", mobile=f"99900010{i:02d}", is_approved=False
        )

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(admin_en)}")

    resp = client.get(f"{reverse('members:pending-approvals')}?page=1&page_size=10")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["count"] == 25
    assert len(resp.data["results"]["users"]) == 10


@pytest.mark.django_db
def test_static_endpoints_return_cache_headers_and_304():
    _make_geo()
    MainCategory.objects.create(name="Retail")
    client = APIClient()

    geo_url = reverse("geography:list-districts")
    r1 = client.get(geo_url)
    assert r1.status_code == status.HTTP_200_OK
    assert "max-age=86400" in r1["Cache-Control"]
    etag = r1["ETag"]

    r2 = client.get(geo_url, HTTP_IF_NONE_MATCH=etag)
    assert r2.status_code == status.HTTP_304_NOT_MODIFIED


@pytest.mark.django_db
def test_business_categories_immediately_reflect_new_rows():
    client = APIClient()
    cat_url = reverse("business:list-main-categories")

    empty_resp = client.get(cat_url)
    assert empty_resp.status_code == status.HTTP_200_OK
    assert empty_resp.data["data"] == []
    assert empty_resp["Cache-Control"] == "no-cache"

    cat = MainCategory.objects.create(name="Services")
    after_cat = client.get(cat_url)
    assert after_cat.status_code == status.HTTP_200_OK
    assert after_cat.data["data"] == [{"id": str(cat.id), "name": "Services"}]
    assert client.get(cat_url, HTTP_IF_NONE_MATCH=after_cat["ETag"]).status_code == status.HTTP_304_NOT_MODIFIED

    sub_url = reverse("business:list-sub-categories", kwargs={"id": str(cat.id)})
    empty_sub = client.get(sub_url)
    assert empty_sub.status_code == status.HTTP_200_OK
    assert empty_sub.data["data"] == []
    assert empty_sub["Cache-Control"] == "no-cache"

    sub = SubCategory.objects.create(main_category=cat, name="Consulting")
    after_sub = client.get(sub_url)
    assert after_sub.status_code == status.HTTP_200_OK
    assert after_sub.data["data"] == [{"id": str(sub.id), "name": "Consulting"}]


@pytest.mark.django_db
def test_auth_401_contract_and_refresh_token():
    district, sub_district, area = _make_geo()
    en, _ = _make_member(district, sub_district, area)
    client = APIClient()
    profile_url = reverse("members:my-profile")

    r_missing = client.get(profile_url)
    assert r_missing.status_code == status.HTTP_401_UNAUTHORIZED
    assert r_missing.data["status"] is False
    assert r_missing.data["code"] == "token_invalid"

    expired = RefreshToken.for_user(en)
    expired.payload["exp"] = int((datetime.now(timezone.utc) - timedelta(minutes=5)).timestamp())
    r_exp = client.get(profile_url, HTTP_AUTHORIZATION=f"Bearer {str(expired)}")
    assert r_exp.status_code == status.HTTP_401_UNAUTHORIZED
    assert r_exp.data["code"] == "token_expired"

    token = generate_member_jwt(en)
    r_ref = client.post(reverse("members:refresh-token"), data={"token": token}, format="json")
    assert r_ref.status_code == status.HTTP_200_OK
    assert r_ref.data["status"] is True
    assert r_ref.data["token"]

    r_prof = client.get(profile_url, HTTP_AUTHORIZATION=f"Bearer {r_ref.data['token']}")
    assert r_prof.status_code == status.HTTP_200_OK
    assert "completion_percentage" in r_prof.data["member_data"]


@pytest.mark.django_db
def test_idempotent_business_create_and_pending_register():
    district, sub_district, area = _make_geo()
    en, _ = _make_member(district, sub_district, area)
    cat = MainCategory.objects.create(name="Retail")
    sub = SubCategory.objects.create(main_category=cat, name="Shop")

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(en)}")
    url = reverse("business:create")
    payload = {
        "category": str(cat.id),
        "sub_category": str(sub.id),
        "name": "Idem Biz",
        "address": "Main St",
        "whatsapp": "9999999999",
        "phone": "9999999999",
    }

    r1 = client.post(url, data=payload, format="json", HTTP_IDEMPOTENCY_KEY="key-123")
    r2 = client.post(url, data=payload, format="json", HTTP_IDEMPOTENCY_KEY="key-123")
    assert r1.status_code == status.HTTP_200_OK
    assert r2.status_code == status.HTTP_200_OK
    assert r1.data["data"]["id"] == r2.data["data"]["id"]
    assert Business.objects.filter(business_name="Idem Biz").count() == 1

    reg_url = reverse("members:register")
    reg_payload = {
        "name": "Pending User",
        "guj_name": "પેન્ડિંગ",
        "district": str(district.id),
        "sub_district": str(sub_district.id),
        "village": str(area.id),
        "mobile": "8888877777",
        "email": "pending@example.com",
        "password": "strongpassword123",
    }
    p1 = client.post(reg_url, data=reg_payload, format="json")
    p2 = client.post(reg_url, data=reg_payload, format="json")
    assert p1.status_code == status.HTTP_200_OK
    assert p2.status_code == status.HTTP_200_OK
    assert MemberEnglish.objects.filter(email="pending@example.com").count() == 1


@pytest.mark.django_db
def test_onesignal_endpoint_with_throttle_and_idempotency():
    district, sub_district, area = _make_geo()
    en, _ = _make_member(district, sub_district, area)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(en)}")
    url = reverse("members:onesignal")

    r1 = client.post(url, data={"onesignal_id": "player-abc"}, format="json")
    r2 = client.post(url, data={"onesignal_id": "player-abc"}, format="json")
    assert r1.status_code == status.HTTP_200_OK
    assert r2.status_code == status.HTTP_200_OK
    en.refresh_from_db()
    assert en.onesignal_player == "player-abc"
