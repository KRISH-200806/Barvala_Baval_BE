import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.business.models import Business, BusinessReport, MainCategory, SubCategory
from apps.geography.models import Area, District, SubDistrict
from apps.members.models import MemberEnglish, MemberGujarati
from apps.members.tokens import generate_member_jwt


@pytest.mark.django_db
def test_report_business_flow():
    client = APIClient()

    # 1. Setup geography
    district = District.objects.create(name="Rajkot")
    sub_district = SubDistrict.objects.create(name="Jetpur", district=district)
    area = Area.objects.create(name="Jetpur City", sub_district=sub_district)

    # 2. Setup category and business
    main_cat = MainCategory.objects.create(name="Retail")
    sub_cat = SubCategory.objects.create(name="Grocery", main_category=main_cat)

    # 3. Create business owner
    owner = MemberEnglish.objects.create(
        name="Owner",
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="1234567890",
        resident_address="Address 1",
        email="owner@example.com",
        password="hashedpassword123",
        is_approved=True,
    )
    owner_guj = MemberGujarati.objects.create(
        member=owner,
        name="ઓનર",
        father_name="ફાધર",
        surname="સભાયા",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="1234567890",
        resident_address="Address 1",
        email="owner@example.com",
        password="hashedpassword123",
        is_approved=True,
    )

    business = Business.objects.create(
        member=owner,
        member_guj=owner_guj,
        business_type=main_cat,
        business_sub_category=sub_cat,
        business_name="Sabhaya Stores",
        business_address="Main Bazar",
        phone_number="1111111111",
        whatsapp_number="1111111111",
        approval_status=Business.ApprovalStatus.APPROVED,
    )

    # 4. Create reporter
    reporter = MemberEnglish.objects.create(
        name="Reporter",
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="9876543210",
        resident_address="Address 2",
        email="reporter@example.com",
        password="hashedpassword123",
        is_approved=True,
    )

    # 5. Create admin
    admin = MemberEnglish.objects.create(
        name="Admin",
        father_name="Father",
        surname="Sabhaya",
        district=district,
        sub_district=sub_district,
        area=area,
        mobile_number="9999999999",
        resident_address="Address 3",
        email="admin@example.com",
        password="hashedpassword123",
        is_approved=True,
        is_admin=True,
    )

    # --- Step 1: User reports business ---
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(reporter)}")
    report_url = reverse("business:report-business")
    res = client.post(
        report_url, {"business_id": business.id, "reason": "Selling expired items"}
    )
    assert res.status_code == status.HTTP_200_OK
    assert (
        res.data["message"] == "Your report has been sent for verification."
    )
    assert BusinessReport.objects.filter(
        business=business, reporter=reporter
    ).exists()

    report = BusinessReport.objects.get(business=business, reporter=reporter)
    assert report.status == BusinessReport.ReportStatus.PENDING

    # --- Step 2: Admin views reports ---
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(admin)}")
    list_url = reverse("business:list-reports")
    res = client.get(list_url, {"status": "pending"})
    assert res.status_code == status.HTTP_200_OK
    reports_list = res.data["results"]["reports"]
    assert len(reports_list) == 1
    assert reports_list[0]["report_id"] == report.id

    # --- Step 3: Admin rejects report (requires rejection_reason) ---
    resolve_url = reverse("business:resolve-report")
    # Missing rejection reason
    res = client.post(
        resolve_url, {"report_id": report.id, "approve": False, "rejection_reason": ""}
    )
    assert res.status_code == status.HTTP_400_BAD_REQUEST

    # Valid rejection
    res = client.post(
        resolve_url,
        {
            "report_id": report.id,
            "approve": False,
            "rejection_reason": "No evidence found",
        },
    )
    assert res.status_code == status.HTTP_200_OK
    report.refresh_from_db()
    assert report.status == BusinessReport.ReportStatus.REJECTED
    assert report.rejection_reason == "No evidence found"

    # Business should still be approved
    business.refresh_from_db()
    assert business.approval_status == Business.ApprovalStatus.APPROVED

    # --- Step 4: Admin approves report ---
    # User reports again
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(reporter)}")
    res = client.post(
        report_url, {"business_id": business.id, "reason": "Selling expired items"}
    )
    assert res.status_code == status.HTTP_200_OK
    report.refresh_from_db()
    assert report.status == BusinessReport.ReportStatus.PENDING

    # Admin approves
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(admin)}")
    res = client.post(resolve_url, {"report_id": report.id, "approve": True})
    assert res.status_code == status.HTTP_200_OK

    report.refresh_from_db()
    assert report.status == BusinessReport.ReportStatus.APPROVED

    # Business should now be declined
    business.refresh_from_db()
    assert business.approval_status == Business.ApprovalStatus.DECLINED
    assert business.status is False

    # Verify owner cannot report their own business
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generate_member_jwt(owner)}")
    res = client.post(
        report_url, {"business_id": business.id, "reason": "Self reporting"}
    )
    assert res.status_code == status.HTTP_400_BAD_REQUEST

