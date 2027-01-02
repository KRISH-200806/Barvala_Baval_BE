from bson import ObjectId
from django.db.models import Q
from rest_framework.views import APIView

from apps.business.models import Business
from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import BlockedMember, MemberEnglish, MemberGujarati
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


class GetMemberByIdView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def get(self, request, id):
        translations = get_translations(request)
        language = request.GET.get("language", "en")

        if not ObjectId.is_valid(str(id)):
            return api_response(
                ok=False, message=translations.get("user_not_found", "User not found"), http_code=400
            )

        en_member = (
            MemberEnglish.objects.select_related("area", "sub_district", "district")
            .filter(id=id, is_deleted=False)
            .first()
        )
        gu_member = None
        if not en_member or language == "gu":
            gu_member = (
                MemberGujarati.objects.select_related("area", "sub_district", "district")
                .filter(id=id, is_deleted=False)
                .first()
            )
            if not gu_member and en_member and language == "gu":
                gu_member = (
                    MemberGujarati.objects.select_related("area", "sub_district", "district")
                    .filter(member=en_member, is_deleted=False)
                    .first()
                )

        if not gu_member and not en_member:
            return api_response(
                ok=False, message=translations.get("user_not_found", "User not found"), http_code=400
            )

        target_id = en_member.id if en_member else gu_member.member_id
        if BlockedMember.objects.filter(
            Q(blocker=request.user, blocked_id=target_id) | Q(blocker_id=target_id, blocked=request.user)
        ).exists():
            return api_response(
                ok=False, message=translations.get("user_not_found", "User not found"), http_code=400
            )

        member = gu_member if (language == "gu" and gu_member) else en_member

        if language == "gu" and gu_member:
            businesses = Business.objects.select_related("business_type", "business_sub_category").filter(
                member_guj=gu_member, is_deleted=False, approval_status=Business.ApprovalStatus.APPROVED
            )
        elif en_member:
            businesses = Business.objects.select_related("business_type", "business_sub_category").filter(
                member=en_member, is_deleted=False, approval_status=Business.ApprovalStatus.APPROVED
            )
        else:
            businesses = Business.objects.none()

        valid_businesses = [
            b for b in businesses
            if b.business_name and b.business_type and b.business_sub_category and b.phone_number and b.whatsapp_number
        ]

        business_data = [
            {
                "business_id": b.id,
                "category": b.business_type.name,
                "sub_category": b.business_sub_category.name,
                "name": b.business_name,
                "address": b.business_address,
                "phone": b.phone_number,
                "whatsapp": b.whatsapp_number,
                "banner": get_full_media_url(b.business_banner, request),
                "profile": get_full_media_url(member.profile_image, request),
            }
            for b in valid_businesses
        ]

        member_data = {
            "id": member.id,
            "profile_image": get_full_media_url(member.profile_image, request),
            "name": member.name,
            "father_name": member.father_name,
            "surname": member.surname,
            "email": member.email,
            "blood_group": member.blood_group,
            "resident_address": member.resident_address,
            "village": member.area.name if member.area else "",
            "sub_division": member.sub_district.name if member.sub_district else "",
            "district": member.district.name if member.district else "",
            "is_volunteer": member.is_volunteer,
            "gender": member.gender,
            "phone_number": member.mobile_number,
            "education": member.education,
            "date_of_birth": member.date_of_birth,
            "business_details": business_data,
        }

        return api_response(
            ok=True,
            message=translations.get("user_and_business_details", "User and business details fetched successfully"),
            user_data=member_data,
        )
