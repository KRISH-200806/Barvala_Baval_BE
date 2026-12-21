import random
from datetime import date
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password

from apps.users.models import User
from apps.geography.models import District, SubDistrict, Area
from apps.members.models import MemberEnglish, MemberGujarati
from apps.business.models import Business, MainCategory, SubCategory
from apps.events.models import Announcements, FunctionSchedule, Gallery, GalleryImage, Notification
from apps.gallery.models import SnehmilanYear, SnehmilanAsset, PublicFolder, PublicImage


class Command(BaseCommand):
    help = "Seeds 5 records of mock data for testing and local development across required tables."

    def handle(self, *args, **options):
        self.stdout.write("Cleaning up existing mock data...")

        # 1. Cleanup
        User.objects.filter(username__startswith="mock_").delete()
        MemberEnglish.objects.filter(email__startswith="mock_member").delete()
        Announcements.objects.filter(title__startswith="Mock Announcement").delete()
        FunctionSchedule.objects.filter(title__startswith="Mock Function").delete()
        Notification.objects.filter(message__startswith="Mock Notification").delete()
        SnehmilanYear.objects.filter(year__startswith="Mock Year").delete()
        PublicFolder.objects.filter(folder_name__startswith="Mock Folder").delete()
        Gallery.objects.filter(title__startswith="Mock Gallery").delete()

        self.stdout.write("Seeding Users...")
        # 2. Users
        for i in range(1, 6):
            User.objects.create(
                username=f"mock_user_{i}",
                email=f"mock_user_{i}@example.com",
                password=make_password("password123"),
                role=User.Role.ADMIN if i <= 2 else User.Role.MEMBER,
                is_staff=True if i <= 2 else False,
                is_superuser=True if i == 1 else False,
            )

        self.stdout.write("Fetching Geography data...")
        # 3. Geography fallback setup
        areas = list(Area.objects.all())
        if not areas:
            self.stdout.write("No geography data found. Creating mock geography...")
            district = District.objects.create(name="Mock District")
            sub_district = SubDistrict.objects.create(name="Mock SubDistrict", district=district)
            areas = [
                Area.objects.create(name=f"Mock Area {i}", sub_district=sub_district)
                for i in range(1, 6)
            ]
        else:
            areas = random.sample(areas, min(5, len(areas)))

        self.stdout.write("Seeding Members...")
        # 4. Members
        members_en = []
        for i in range(1, 6):
            area = random.choice(areas)
            sub_district = area.sub_district
            district = sub_district.district

            en_member = MemberEnglish.objects.create(
                name=f"Mock Member {i}",
                father_name=f"Father {i}",
                district=district,
                sub_district=sub_district,
                area=area,
                mobile_number=f"999999990{i}",
                email=f"mock_member_{i}@example.com",
                password=make_password("password123"),
                gender="Male" if i % 2 == 0 else "Female",
                is_approved=True,
                is_admin=True if i == 1 else False,
                resident_address=f"Mock Address {i}",
                blood_group="O+",
                date_of_birth="1995-01-01",
            )
            members_en.append(en_member)

            MemberGujarati.objects.create(
                member=en_member,
                name=f"મોક મેમ્બર {i}",
                father_name=f"પિતા {i}",
                district=district,
                sub_district=sub_district,
                area=area,
                mobile_number=f"999999990{i}",
                email=f"mock_member_{i}@example.com",
                password=make_password("password123"),
                gender="Male" if i % 2 == 0 else "Female",
                is_approved=True,
                is_admin=True if i == 1 else False,
                resident_address=f"મોક સરનામું {i}",
                blood_group="O+",
                date_of_birth="1995-01-01",
            )

        self.stdout.write("Seeding Business data...")
        # 5. Business Categories fallback setup
        subcategories = list(SubCategory.objects.all())
        if not subcategories:
            self.stdout.write("No business categories found. Creating mock category...")
            main_cat = MainCategory.objects.create(name="Mock Category")
            subcategories = [
                SubCategory.objects.create(name=f"Mock SubCategory {i}", main_category=main_cat)
                for i in range(1, 6)
            ]

        # 6. Businesses
        for i in range(1, 6):
            sub_cat = random.choice(subcategories)
            main_cat = sub_cat.main_category
            member_en = members_en[i - 1]
            member_gu = MemberGujarati.objects.get(member=member_en)

            Business.objects.create(
                member=member_en,
                member_guj=member_gu,
                business_type=main_cat,
                business_sub_category=sub_cat,
                business_name=f"Mock Business {i}",
                business_address=f"Mock Business Address {i}",
                phone_number=f"888888880{i}",
                whatsapp_number=f"888888880{i}",
                approval_status=Business.ApprovalStatus.APPROVED,
            )

        self.stdout.write("Seeding Events...")
        # 7. Events
        for i in range(1, 6):
            Announcements.objects.create(
                title=f"Mock Announcement {i}",
                date=date.today(),
                show_result_button=True if i == 1 else False,
            )
            FunctionSchedule.objects.create(
                title=f"Mock Function {i}",
                date=date.today(),
                description=f"Mock Description {i}",
                display_no=str(i),
            )
            Notification.objects.create(
                mobile_number=f"999999990{i}",
                message=f"Mock Notification {i}",
                date=date.today(),
            )

        self.stdout.write("Seeding Gallery & Snehmilan assets...")
        # 8. Gallery / Snehmilan
        for i in range(1, 6):
            Gallery.objects.create(
                title=f"Mock Gallery {i}",
                type="event",
                status=True,
            )
            folder = PublicFolder.objects.create(
                folder_id=f"mock_folder_{i}",
                folder_name=f"Mock Folder {i}",
            )
            PublicImage.objects.create(
                folder=folder,
                image_id=f"mock_image_{i}",
                name=f"Mock Image {i}",
                type="image/png",
                image_url=f"http://example.com/mock_image_{i}.png",
            )
            year = SnehmilanYear.objects.create(
                year=f"Mock Year {2020+i}",
            )
            SnehmilanAsset.objects.create(
                year=year,
                url=f"http://example.com/mock_asset_{i}.pdf",
            )

        self.stdout.write(self.style.SUCCESS("Successfully seeded mock data!"))
