from rest_framework.views import APIView

from apps.business.models import Business
from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import MemberGujarati
from apps.members.services.profile_completion import calculate_profile_completion
from main.responses import api_response
from main.translations import get_request_language, get_translations
from main.utils import get_full_media_url


class GetMyProfileView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def get(self, request):
        translations = get_translations(request)
        language = get_request_language(request)
        en_member = request.user

        gu_member = (
            MemberGujarati.objects.select_related("area", "sub_district", "district")
            .filter(member=en_member)
            .first()
        )

        if language == "gu":
            profile_source = gu_member or en_member
            businesses = (
                Business.objects.select_related("business_type", "business_sub_category")
                .filter(member_guj=gu_member, is_deleted=False)
                if gu_member
                else []
            )
        else:
            profile_source = en_member
            businesses = Business.objects.select_related("business_type", "business_sub_category").filter(
                member=en_member, is_deleted=False
            )

        profile_img = profile_source.profile_image or en_member.profile_image
        village_name = profile_source.area.name if profile_source.area else ""

        member_data = {
            "id": en_member.id,
            "profile_image": get_full_media_url(profile_img, request),
            "name": profile_source.name,
            "father_name": profile_source.father_name,
            "surname": profile_source.surname,
            "guj_name": gu_member.name if gu_member else "",
            "guj_father_name": gu_member.father_name if gu_member else "",
            "guj_surname": gu_member.surname if gu_member else "",
            "guj_village": gu_member.area.name if (gu_member and gu_member.area) else village_name,
            "email": profile_source.email,
            "blood_group": profile_source.blood_group,
            "resident_address": profile_source.resident_address,
            "village": village_name,
            "sub_division": profile_source.sub_district.name if profile_source.sub_district else "",
            "district": profile_source.district.name if profile_source.district else "",
            "is_volunteer": profile_source.is_volunteer,
            "gender": profile_source.gender,
            "phone_number": profile_source.mobile_number,
            "date_of_birth": profile_source.date_of_birth,
            "education": profile_source.education,
            "completion_percentage": calculate_profile_completion(profile_source),
        }

        member_data["business_details"] = [
            {
                "business_id": b.id,
                "category": b.business_type.name,
                "sub_category": b.business_sub_category.name,
                "name": b.business_name,
                "address": b.business_address,
                "phone": b.phone_number,
                "whatsapp": b.whatsapp_number,
                "banner": get_full_media_url(b.business_banner, request),
                "approval_status": b.approval_status,
                "admin_note": b.admin_note or "",
            }
            for b in businesses
            if b.business_name and b.business_type and b.business_sub_category
        ]

        return api_response(
            ok=True,
            message=translations.get("user_and_business_details", "User and business details fetched successfully"),
            member_data=member_data,
        )
