from bson import ObjectId
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.business.models import Business, MainCategory, SubCategory
from apps.geography.models import Area, District, SubDistrict
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.tokens import generate_member_jwt


def _create_member(district, sub_district, area, *, name, email, mobile, gu_name=None):
    en = MemberEnglish.objects.create(
        name=name,
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile,
        email=email,
        password="hashedpassword123",
        is_approved=True,
    )
    gu = MemberGujarati.objects.create(
        member=en,
        name=gu_name or name,
        father_name="પિતા",
        surname="સભાયા",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number=mobile,
        email=email,
        password="hashedpassword123",
        is_approved=True,
    )
    return en, gu


def _create_business(en, gu, cat, sub_cat, name, *, approval_status=Business.ApprovalStatus.APPROVED, active=True, deleted=False):
    return Business.objects.create(
        member=en,
        member_guj=gu,
        business_type=cat,
        business_sub_category=sub_cat,
        business_name=name,
        approval_status=approval_status,
        status=active,
        is_deleted=deleted,
    )


@pytest.mark.django_db
def test_list_members_business_filters_and_deduplication():
    district = District.objects.create(name="Amreli")
    sub_district = SubDistrict.objects.create(name="Kunkavav Vadia", district=district)
    area_a = Area.objects.create(name="Barvala Baval", sub_district=sub_district)
    area_b = Area.objects.create(name="Devalki", sub_district=sub_district)

    cat_retail = MainCategory.objects.create(name="Retail")
    cat_tech = MainCategory.objects.create(name="Tech")
    sub_grocery = SubCategory.objects.create(main_category=cat_retail, name="Grocery")
    sub_clothes = SubCategory.objects.create(main_category=cat_retail, name="Clothes")
    sub_software = SubCategory.objects.create(main_category=cat_tech, name="Software")

    viewer, _ = _create_member(district, sub_district, area_a, name="Viewer", email="viewer@example.com", mobile="9000000000")
    m1, m1_gu = _create_member(district, sub_district, area_a, name="Ramesh", email="m1@example.com", mobile="9000000001", gu_name="રમેશ")
    m2, m2_gu = _create_member(district, sub_district, area_a, name="Mahesh", email="m2@example.com", mobile="9000000002")
    m3, m3_gu = _create_member(district, sub_district, area_b, name="Rameshbhai", email="m3@example.com", mobile="9000000003")
    m_pending, m_pending_gu = _create_member(district, sub_district, area_a, name="PendingBiz", email="m4@example.com", mobile="9000000004")

    # m1 owns TWO approved businesses in Retail/Grocery (must appear once)
    _create_business(m1, m1_gu, cat_retail, sub_grocery, "Ramesh Kirana 1")
    _create_business(m1, m1_gu, cat_retail, sub_grocery, "Ramesh Kirana 2")
    # m2 owns approved Retail/Clothes
    _create_business(m2, m2_gu, cat_retail, sub_clothes, "Mahesh Garments")
    # m3 owns approved Tech/Software in area_b
    _create_business(m3, m3_gu, cat_tech, sub_software, "Ramesh Tech")
    # m_pending only has unapproved / inactive / deleted businesses
    _create_business(m_pending, m_pending_gu, cat_retail, sub_grocery, "Pending Biz", approval_status=Business.ApprovalStatus.PENDING)
    _create_business(m_pending, m_pending_gu, cat_retail, sub_grocery, "Inactive Biz", active=False)
    _create_business(m_pending, m_pending_gu, cat_retail, sub_grocery, "Deleted Biz", deleted=True)

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(viewer)}")
    url = reverse("members:list-members")

    # 1. Unfiltered returns all 5 approved members
    res_all = client.get(url)
    assert res_all.status_code == status.HTTP_200_OK
    assert res_all.data["count"] == 5
    assert res_all.data["results"]["status"] is True

    # 2. Category only: matches m1 (once) + m2 = 2
    res_cat = client.get(url, {"category": str(cat_retail.id)})
    assert res_cat.status_code == status.HTTP_200_OK
    assert res_cat.data["count"] == 2
    cat_ids = [u["id"] for u in res_cat.data["results"]["users_data"]]
    assert set(cat_ids) == {m1.id, m2.id}

    # 3. Sub-category only + priority over category/business: matches m1 only
    res_sub = client.get(
        url,
        {
            "sub_category": str(sub_grocery.id),
            "category": str(cat_tech.id),
            "business": str(cat_tech.id),
        },
    )
    assert res_sub.status_code == status.HTTP_200_OK
    assert res_sub.data["count"] == 1
    assert [u["id"] for u in res_sub.data["results"]["users_data"]] == [m1.id]

    # 4. Business fallback param (matches category OR sub_category)
    res_biz_cat = client.get(url, {"business": str(cat_retail.id)})
    assert res_biz_cat.data["count"] == 2
    assert {u["id"] for u in res_biz_cat.data["results"]["users_data"]} == {m1.id, m2.id}

    res_biz_sub = client.get(url, {"business": str(sub_software.id)})
    assert res_biz_sub.data["count"] == 1
    assert [u["id"] for u in res_biz_sub.data["results"]["users_data"]] == [m3.id]

    # 5. Combined village + business + name (AND)
    res_combo = client.get(
        url,
        {"village": str(area_a.id), "business": str(cat_retail.id), "name": "Ramesh"},
    )
    assert res_combo.status_code == status.HTTP_200_OK
    assert res_combo.data["count"] == 1
    assert [u["id"] for u in res_combo.data["results"]["users_data"]] == [m1.id]

    # 6. Gujarati mode matches MemberGujarati owners cleanly
    res_gu = client.get(url, {"language": "gu", "sub_category": str(sub_grocery.id)})
    assert res_gu.status_code == status.HTTP_200_OK
    assert res_gu.data["count"] == 1
    assert [u["id"] for u in res_gu.data["results"]["users_data"]] == [m1_gu.id]

    # 7. Empty match & invalid ObjectId return count=0, users_data=[] without 500
    for bad_params in ({"sub_category": str(ObjectId())}, {"category": "invalid-id"}, {"business": "123"}):
        res_empty = client.get(url, bad_params)
        assert res_empty.status_code == status.HTTP_200_OK
        assert res_empty.data["count"] == 0
        assert res_empty.data["next"] is None
        assert res_empty.data["previous"] is None
        assert res_empty.data["results"]["status"] is True
        assert res_empty.data["results"]["users_data"] == []


@pytest.mark.django_db
def test_list_members_business_filter_pagination_no_duplicates():
    district = District.objects.create(name="Amreli")
    sub_district = SubDistrict.objects.create(name="Kunkavav Vadia", district=district)
    area = Area.objects.create(name="Barvala Baval", sub_district=sub_district)
    cat = MainCategory.objects.create(name="Manufacturing")
    sub = SubCategory.objects.create(main_category=cat, name="Textiles")

    viewer, _ = _create_member(district, sub_district, area, name="Viewer", email="v@example.com", mobile="9111111110")
    expected_ids = set()
    for i in range(5):
        en, gu = _create_member(district, sub_district, area, name=f"Owner{i}", email=f"o{i}@example.com", mobile=f"911111112{i}")
        _create_business(en, gu, cat, sub, f"Biz {i}A")
        _create_business(en, gu, cat, sub, f"Biz {i}B")
        expected_ids.add(en.id)

    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(viewer)}")
    url = reverse("members:list-members")

    p1 = client.get(url, {"category": str(cat.id), "page": 1, "page_size": 2})
    p2 = client.get(url, {"category": str(cat.id), "page": 2, "page_size": 2})
    p3 = client.get(url, {"category": str(cat.id), "page": 3, "page_size": 2})

    assert p1.data["count"] == 5
    ids1 = [u["id"] for u in p1.data["results"]["users_data"]]
    ids2 = [u["id"] for u in p2.data["results"]["users_data"]]
    ids3 = [u["id"] for u in p3.data["results"]["users_data"]]

    assert len(ids1) == 2 and len(ids2) == 2 and len(ids3) == 1
    combined = ids1 + ids2 + ids3
    assert len(combined) == len(set(combined)) == 5
    assert set(combined) == expected_ids
