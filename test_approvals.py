import os
import django
from django.test import RequestFactory

# Initialize Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
django.setup()

from apps.members.models import MemberEnglish, MemberGujarati
from apps.geography.models import Area
from apps.members.views.list_pending_approvals import ListPendingApprovalsView

def run_test():
    print("=== Testing ListPendingApprovalsView Village Filtering ===")

    # 1. Get two different areas (villages)
    areas = list(Area.objects.select_related("sub_district", "sub_district__district").order_by("id")[:2])
    if len(areas) < 2:
        print("Areas not found. Make sure geography data is seeded.")
        return
    area_a, area_b = areas[0], areas[1]
    print(f"Area A: {area_a.name} (ID: {area_a.id})")
    print(f"Area B: {area_b.name} (ID: {area_b.id})")

    # 2. Get or Create Admin in Area A
    admin_email = "test_admin_area_a@example.com"
    admin_mobile = "9999999991"
    admin, created = MemberEnglish.objects.get_or_create(
        email=admin_email,
        defaults={
            "name": "Admin Area A",
            "father_name": "Father",
            "district_id": area_a.sub_district.district_id,
            "sub_district_id": area_a.sub_district_id,
            "area_id": area_a.id,
            "mobile_number": admin_mobile,
            "password": "hashed_password",
            "is_admin": True,
            "is_approved": True,
        }
    )
    if created:
        print(f"Created Admin in Area A (ID: {admin.id})")
    else:
        # Make sure the area is set correctly
        admin.area = area_a
        admin.is_admin = True
        admin.is_approved = True
        admin.save()
        print(f"Using existing Admin in Area A (ID: {admin.id})")

    # 3. Create a pending user in Area A (Same Village)
    user_a_email = "user_area_a@example.com"
    user_a_mobile = "9999999992"
    user_a, created_a = MemberEnglish.objects.get_or_create(
        email=user_a_email,
        defaults={
            "name": "User Area A",
            "father_name": "Father",
            "district_id": area_a.sub_district.district_id,
            "sub_district_id": area_a.sub_district_id,
            "area_id": area_a.id,
            "mobile_number": user_a_mobile,
            "password": "hashed_password",
            "is_approved": False,
        }
    )
    if created_a:
        # Create corresponding Gujarati record
        MemberGujarati.objects.create(
            member=user_a,
            name="કૃણાલ એ",
            father_name="મનસુખભાઈ",
            district_id=area_a.sub_district.district_id,
            sub_district_id=area_a.sub_district_id,
            area_id=area_a.id,
            mobile_number=user_a_mobile,
            email=user_a_email,
            password="hashed_password",
            is_approved=False,
        )
        print(f"Created Pending User in Area A (ID: {user_a.id})")
    else:
        user_a.area = area_a
        user_a.is_approved = False
        user_a.save()
        print(f"Using existing Pending User in Area A (ID: {user_a.id})")

    # 4. Create a pending user in Area B (Different Village)
    user_b_email = "user_area_b@example.com"
    user_b_mobile = "9999999993"
    user_b, created_b = MemberEnglish.objects.get_or_create(
        email=user_b_email,
        defaults={
            "name": "User Area B",
            "father_name": "Father",
            "district_id": area_b.sub_district.district_id,
            "sub_district_id": area_b.sub_district_id,
            "area_id": area_b.id,
            "mobile_number": user_b_mobile,
            "password": "hashed_password",
            "is_approved": False,
        }
    )
    if created_b:
        # Create corresponding Gujarati record
        MemberGujarati.objects.create(
            member=user_b,
            name="કૃણાલ બી",
            father_name="મનસુખભાઈ",
            district_id=area_b.sub_district.district_id,
            sub_district_id=area_b.sub_district_id,
            area_id=area_b.id,
            mobile_number=user_b_mobile,
            email=user_b_email,
            password="hashed_password",
            is_approved=False,
        )
        print(f"Created Pending User in Area B (ID: {user_b.id})")
    else:
        user_b.area = area_b
        user_b.is_approved = False
        user_b.save()
        print(f"Using existing Pending User in Area B (ID: {user_b.id})")

    # 5. Simulate a request to ListPendingApprovalsView by Admin Area A
    factory = RequestFactory()
    django_request = factory.get("/api/members/pending-approvals/")
    django_request.user = admin

    # Disable authentication/permissions for this unit test so we don't need real JWT tokens
    view = ListPendingApprovalsView()
    view.authentication_classes = []
    view.permission_classes = []

    # Override initialize_request to inject request.user directly
    def custom_initialize_request(request, *args, **kwargs):
        drf_request = ListPendingApprovalsView.initialize_request(view, request, *args, **kwargs)
        drf_request._user = admin
        return drf_request
    view.initialize_request = custom_initialize_request

    # Run dispatch to simulate the full GET view lifecycle
    response = view.dispatch(django_request)

    print("\n=== View Response Status ===")
    print("Status Code:", response.status_code)
    print("Data:", response.data)

    # 6. Verify assertions
    users_returned = response.data.get("users", [])
    returned_ids = [u["id"] for u in users_returned]

    print("\n=== Validation Results ===")
    if user_a.id in returned_ids:
        print("✅ SUCCESS: Pending user in Area A (same village) was returned.")
    else:
        print("❌ FAILURE: Pending user in Area A (same village) was missing.")

    if user_b.id not in returned_ids:
        print("✅ SUCCESS: Pending user in Area B (different village) was NOT returned.")
    else:
        print("❌ FAILURE: Pending user in Area B (different village) was incorrectly returned.")

    # Cleanup test users so we don't pollute the database
    # Deleting MemberEnglish deletes MemberGujarati automatically because of CASCADE
    admin.delete()
    user_a.delete()
    user_b.delete()
    print("\n=== Cleanup Done ===")

if __name__ == "__main__":
    run_test()
