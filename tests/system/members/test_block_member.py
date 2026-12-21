import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.geography.models import Area, District, SubDistrict
from apps.members.models import BlockedMember, MemberEnglish, MemberGujarati
from apps.members.tokens import generate_member_jwt


@pytest.mark.django_db
def test_block_member_flow():
    client = APIClient()

    # 1. Setup geography
    district = District.objects.create(name="Rajkot")
    sub_district = SubDistrict.objects.create(name="Jetpur", district=district)
    area = Area.objects.create(name="Jetpur City", sub_district=sub_district)

    # 2. Create blocker
    blocker = MemberEnglish.objects.create(
        name="Blocker",
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="1234567890",
        resident_address="Address 1",
        email="blocker@example.com",
        password="hashedpassword123",
        is_approved=True,
    )
    # create parallel Gujarati record as per conventions
    MemberGujarati.objects.create(
        member=blocker,
        name="બ્લોકર",
        father_name="ફાધર",
        surname="સભાયા",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="1234567890",
        resident_address="Address 1",
        email="blocker@example.com",
        password="hashedpassword123",
        is_approved=True,
    )

    # 3. Create target (to be blocked)
    target = MemberEnglish.objects.create(
        name="Target",
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="9876543210",
        resident_address="Address 2",
        email="target@example.com",
        password="hashedpassword123",
        is_approved=True,
    )
    MemberGujarati.objects.create(
        member=target,
        name="ટાર્ગેટ",
        father_name="ફાધર",
        surname="સભાયા",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="9876543210",
        resident_address="Address 2",
        email="target@example.com",
        password="hashedpassword123",
        is_approved=True,
    )

    # 4. Create another member (third party)
    other = MemberEnglish.objects.create(
        name="Other",
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="5555555555",
        resident_address="Address 3",
        email="other@example.com",
        password="hashedpassword123",
        is_approved=True,
    )

    # Authenticate as blocker
    token = generate_member_jwt(blocker)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # Verify target is visible initially
    list_url = reverse("members:list-members")
    res = client.get(list_url)
    assert res.status_code == status.HTTP_200_OK
    member_ids = [m["id"] for m in res.data["results"]["users_data"]]
    assert target.id in member_ids

    # Block target
    block_url = reverse("members:block-member")
    block_payload = {"blocked_id": target.id, "action": "block"}
    res = client.post(block_url, block_payload)
    assert res.status_code == status.HTTP_200_OK
    assert BlockedMember.objects.filter(blocker=blocker, blocked=target).exists()

    # Verify target is NO LONGER visible in list/search results for blocker
    res = client.get(list_url)
    assert res.status_code == status.HTTP_200_OK
    member_ids = [m["id"] for m in res.data["results"]["users_data"]]
    assert target.id not in member_ids

    # Verify blocker cannot view target's details by ID directly
    detail_url = reverse("members:member-by-id", args=[target.id])
    res = client.get(detail_url)
    assert res.status_code == status.HTTP_400_BAD_REQUEST

    # Verify target cannot view blocker's details
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(target)}")
    detail_url = reverse("members:member-by-id", args=[blocker.id])
    res = client.get(detail_url)
    assert res.status_code == status.HTTP_400_BAD_REQUEST

    # Verify blocker is NO LONGER visible in list/search results for target (mutual block)
    res = client.get(list_url)
    assert res.status_code == status.HTTP_200_OK
    member_ids = [m["id"] for m in res.data["results"]["users_data"]]
    assert blocker.id not in member_ids

    # Verify target is still visible to the other member
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(other)}")
    res = client.get(list_url)

    assert res.status_code == status.HTTP_200_OK
    member_ids = [m["id"] for m in res.data["results"]["users_data"]]
    assert target.id in member_ids

    # Blocker unblocks target
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    unblock_payload = {"blocked_id": target.id, "action": "unblock"}
    res = client.post(block_url, unblock_payload)
    assert res.status_code == status.HTTP_200_OK
    assert not BlockedMember.objects.filter(blocker=blocker, blocked=target).exists()

    # Verify target is visible again
    res = client.get(list_url)
    assert res.status_code == status.HTTP_200_OK
    member_ids = [m["id"] for m in res.data["results"]["users_data"]]
    assert target.id in member_ids

    # Verify blocker cannot block themselves
    self_block_payload = {"blocked_id": blocker.id, "action": "block"}
    res = client.post(block_url, self_block_payload)
    assert res.status_code == status.HTTP_400_BAD_REQUEST

    # 5. Create admin member
    admin_member = MemberEnglish.objects.create(
        name="Admin",
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="9999999999",
        resident_address="Address 4",
        email="admin@example.com",
        password="hashedpassword123",
        is_approved=True,
        is_admin=True,
    )

    # Verify admin blocker cannot block target
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(admin_member)}")
    admin_block_payload = {"blocked_id": target.id, "action": "block"}
    res = client.post(block_url, admin_block_payload)
    assert res.status_code == status.HTTP_400_BAD_REQUEST

    # Verify blocker cannot block admin target
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    block_admin_payload = {"blocked_id": admin_member.id, "action": "block"}
    res = client.post(block_url, block_admin_payload)
    assert res.status_code == status.HTTP_400_BAD_REQUEST

