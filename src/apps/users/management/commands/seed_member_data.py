import random
from datetime import date
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password

from apps.geography.models import District, SubDistrict, Area
from apps.members.models import MemberEnglish, MemberGujarati
from apps.business.models import Business, MainCategory, SubCategory
from apps.events.models import Announcements, FunctionSchedule, Notification


class Command(BaseCommand):
    help = "Seeds members (Dhruv and 3 new members) with their businesses and event data."

    def handle(self, *args, **options):
        self.stdout.write("Checking/Creating geography database...")
        
        # Case-insensitive robust lookup for geography
        district = District.objects.filter(name__iexact="Surat").first()
        if not district:
            district = District.objects.create(name="Surat")

        sub_district = SubDistrict.objects.filter(name__iexact="Chorasi", district=district).first()
        if not sub_district:
            sub_district = SubDistrict.objects.create(name="Chorasi", district=district)

        area = Area.objects.filter(name__iexact="Bhesan", sub_district=sub_district).first()
        if not area:
            area = Area.objects.create(name="Bhesan", sub_district=sub_district)

        # Members and their businesses data
        members_data = [
            {
                "id": 7,
                "name_en": "Dhruv Anilbhai Sabhaya",
                "father_en": "Anilbhai",
                "name_gu": "ધ્રુવ અનિલભાઈ સભાયા",
                "father_gu": "અનિલભાઈ",
                "email": "dhruv.sabhaya@example.com",
                "mobile": "9876543210",
                "businesses": [
                    {
                        "name": "Dhruv Software Solutions",
                        "cat_name": "Technology & IT",
                        "subcat_name": "Software Development",
                        "address": "701, Tech Park, Surat",
                        "phone": "9876543210",
                    },
                    {
                        "name": "Sabhaya Realty",
                        "cat_name": "Real Estate Services",
                        "subcat_name": "Property Consulting & Brokerage",
                        "address": "102, Diamond Avenue, Chorasi, Surat",
                        "phone": "9876543211",
                    },
                    {
                        "name": "Bhesan Organic Farms",
                        "cat_name": "Agriculture & Farming",
                        "subcat_name": "Organic Produce & Distribution",
                        "address": "Plot 24, Bhesan Village, Surat",
                        "phone": "9876543212",
                    }
                ]
            },
            {
                "id": 8,
                "name_en": "Parth Harshadibhai Sabhaya",
                "father_en": "Harshadibhai",
                "name_gu": "પાર્થ હર્ષદભાઈ સભાયા",
                "father_gu": "હર્ષદભાઈ",
                "email": "parth.sabhaya@example.com",
                "mobile": "9876543220",
                "businesses": [
                    {
                        "name": "Sabhaya Digital Studio",
                        "cat_name": "Technology & IT",
                        "subcat_name": "Software Development",
                        "address": "205, Silver Plaza, Surat",
                        "phone": "9876543220",
                    },
                    {
                        "name": "Parth Builders & Developers",
                        "cat_name": "Real Estate Services",
                        "subcat_name": "Property Consulting & Brokerage",
                        "address": "Shop 12, Royal Arcade, Surat",
                        "phone": "9876543221",
                    },
                    {
                        "name": "Surat Organic Agro",
                        "cat_name": "Agriculture & Farming",
                        "subcat_name": "Organic Produce & Distribution",
                        "address": "Farm House No. 4, Surat",
                        "phone": "9876543222",
                    },
                    {
                        "name": "Sabhaya Dental Care",
                        "cat_name": "Healthcare Services",
                        "subcat_name": "Medical Clinics & Diagnostics",
                        "address": "First Floor, Life Line Hospital, Surat",
                        "phone": "9876543223",
                    }
                ]
            },
            {
                "id": 9,
                "name_en": "Mansukhbhai Kurjibhai Sabhaya",
                "father_en": "Kurjibhai",
                "name_gu": "મનસુખભાઈ કુરજીભાઈ સભાયા",
                "father_gu": "કુરજીભાઈ",
                "email": "mansukh.sabhaya@example.com",
                "mobile": "9876543230",
                "businesses": [
                    {
                        "name": "Mansukh Consultation Services",
                        "cat_name": "Technology & IT",
                        "subcat_name": "Software Development",
                        "address": "402, High Street, Surat",
                        "phone": "9876543230",
                    },
                    {
                        "name": "Kurji Estates",
                        "cat_name": "Real Estate Services",
                        "subcat_name": "Property Consulting & Brokerage",
                        "address": "Office 3, Crystal Tower, Surat",
                        "phone": "9876543231",
                    },
                    {
                        "name": "Sabhaya Farm Fresh",
                        "cat_name": "Agriculture & Farming",
                        "subcat_name": "Organic Produce & Distribution",
                        "address": "NH-8 Bypass, Bhesan, Surat",
                        "phone": "9876543232",
                    },
                    {
                        "name": "Matrushree Clinic",
                        "cat_name": "Healthcare Services",
                        "subcat_name": "Medical Clinics & Diagnostics",
                        "address": "Matrushree Arcade, Surat",
                        "phone": "9876543233",
                    }
                ]
            },
            {
                "id": 10,
                "name_en": "Nirav Rameshbhai Sabhaya",
                "father_en": "Rameshbhai",
                "name_gu": "નીરવ રમેશભાઈ સભાયા",
                "father_gu": "રમેશભાઈ",
                "email": "nirav.sabhaya@example.com",
                "mobile": "9876543240",
                "businesses": [
                    {
                        "name": "Nirav Tech Labs",
                        "cat_name": "Technology & IT",
                        "subcat_name": "Software Development",
                        "address": "A-304, IT Park, Surat",
                        "phone": "9876543240",
                    },
                    {
                        "name": "Ramesh Realty Group",
                        "cat_name": "Real Estate Services",
                        "subcat_name": "Property Consulting & Brokerage",
                        "address": "G-5, Shivalik Complex, Surat",
                        "phone": "9876543241",
                    },
                    {
                        "name": "Green Earth Cultivation",
                        "cat_name": "Agriculture & Farming",
                        "subcat_name": "Organic Produce & Distribution",
                        "address": "Bhesan Village Road, Surat",
                        "phone": "9876543242",
                    },
                    {
                        "name": "Arogya Diagnostic Center",
                        "cat_name": "Healthcare Services",
                        "subcat_name": "Medical Clinics & Diagnostics",
                        "address": "Opp. Civil Hospital, Surat",
                        "phone": "9876543243",
                    }
                ]
            }
        ]

        for m_data in members_data:
            self.stdout.write(f"\nChecking/Creating member: {m_data['name_en']}...")
            
            # 1. Look up by name first (safest and avoids primary key conflicts)
            member_en = MemberEnglish.objects.filter(name=m_data['name_en']).first()
            
            if member_en:
                self.stdout.write(f"Found MemberEnglish by name: {member_en.name} (ID: {member_en.id})")
                if member_en.id != m_data['id']:
                    self.stdout.write(self.style.WARNING(f"Warning: Member exists with ID {member_en.id} instead of {m_data['id']}. Using existing ID."))
            else:
                # 2. Check if the target ID is taken by a different member
                existing_by_id = MemberEnglish.objects.filter(id=m_data['id']).first()
                if existing_by_id:
                    self.stdout.write(self.style.WARNING(f"Warning: ID {m_data['id']} is taken by '{existing_by_id.name}'. Renaming to '{m_data['name_en']}'..."))
                    member_en = existing_by_id
                    member_en.name = m_data['name_en']
                    member_en.father_name = m_data['father_en']
                    member_en.district = district
                    member_en.sub_district = sub_district
                    member_en.area = area
                    member_en.save()
                else:
                    # 3. Create a fresh record with the targeted ID
                    self.stdout.write(f"Creating new MemberEnglish with ID {m_data['id']}...")
                    member_en = MemberEnglish.objects.create(
                        id=m_data['id'],
                        name=m_data['name_en'],
                        father_name=m_data['father_en'],
                        surname="Sabhaya",
                        district=district,
                        sub_district=sub_district,
                        area=area,
                        mobile_number=m_data['mobile'],
                        email=m_data['email'],
                        password=make_password("password123"),
                        resident_address="Bhesan, Chorasi, Surat",
                        blood_group="O+",
                        date_of_birth="2000-01-01",
                        is_approved=True,
                        is_active=True,
                    )

            # Ensure MemberGujarati exists for this member
            member_gu, created = MemberGujarati.objects.get_or_create(
                member=member_en,
                defaults={
                    "name": m_data['name_gu'],
                    "father_name": m_data['father_gu'],
                    "surname": "સભાયા",
                    "district": district,
                    "sub_district": sub_district,
                    "area": area,
                    "mobile_number": member_en.mobile_number,
                    "email": member_en.email,
                    "password": member_en.password,
                    "resident_address": "ભેંસાણ, ચોર્યાસી, સુરત",
                    "blood_group": "O+",
                    "date_of_birth": "2000-01-01",
                    "is_approved": True,
                    "is_active": True,
                }
            )
            if not created:
                # Update Gujarati name if it changed
                if member_gu.name != m_data['name_gu']:
                    member_gu.name = m_data['name_gu']
                    member_gu.father_name = m_data['father_gu']
                    member_gu.save()
                self.stdout.write(f"Found MemberGujarati: {member_gu.name}")

            self.stdout.write(f"Adding businesses for {member_en.name}...")
            for b_data in m_data['businesses']:
                # Ensure categories exist
                cat, _ = MainCategory.objects.get_or_create(name=b_data['cat_name'])
                subcat, _ = SubCategory.objects.get_or_create(name=b_data['subcat_name'], main_category=cat)

                # Create or fetch the business
                b, b_created = Business.objects.get_or_create(
                    member=member_en,
                    business_name=b_data['name'],
                    defaults={
                        "member_guj": member_gu,
                        "business_type": cat,
                        "business_sub_category": subcat,
                        "business_address": b_data['address'],
                        "phone_number": b_data['phone'],
                        "whatsapp_number": b_data['phone'],
                        "approval_status": Business.ApprovalStatus.APPROVED,
                    }
                )
                if b_created:
                    self.stdout.write(f"  - Created business: {b_data['name']}")
                else:
                    self.stdout.write(f"  - Business '{b_data['name']}' already exists.")

        self.stdout.write("\nAdding event data...")
        # Announcements
        ann1, ann1_created = Announcements.objects.get_or_create(
            title="Sabhaya Parivar Annual Meet 2026",
            defaults={
                "date": date(2026, 12, 25),
                "show_result_button": True,
            }
        )
        if ann1_created:
            self.stdout.write("Created announcement: Sabhaya Parivar Annual Meet 2026")

        ann2, ann2_created = Announcements.objects.get_or_create(
            title="Youth Leadership Seminar - Surat",
            defaults={
                "date": date(2026, 9, 15),
                "show_result_button": False,
            }
        )
        if ann2_created:
            self.stdout.write("Created announcement: Youth Leadership Seminar - Surat")

        # Function Schedules
        fs1, fs1_created = FunctionSchedule.objects.get_or_create(
            title="Morning Registration & Welcome Dinner",
            defaults={
                "date": date(2026, 12, 25),
                "description": "Registration of members followed by an opening speech and traditional dinner.",
                "display_no": "1",
            }
        )
        if fs1_created:
            self.stdout.write("Created function schedule: Morning Registration")

        fs2, fs2_created = FunctionSchedule.objects.get_or_create(
            title="Business Networking & Excellence Awards",
            defaults={
                "date": date(2026, 12, 26),
                "description": "Networking session for business owners followed by recognition awards.",
                "display_no": "2",
            }
        )
        if fs2_created:
            self.stdout.write("Created function schedule: Business Networking")

        # Notifications
        for m_data in members_data:
            n, n_created = Notification.objects.get_or_create(
                message=f"Welcome to Sabhaya Parivar community portal, {m_data['name_en'].split()[0]}! Update your profile today.",
                defaults={
                    "mobile_number": m_data['mobile'],
                    "date": date.today(),
                    "status": True,
                }
            )
            if n_created:
                self.stdout.write(f"Created notification for {m_data['name_en']}")

        self.stdout.write(self.style.SUCCESS("\nSuccessfully seeded all member, business, and event data!"))
