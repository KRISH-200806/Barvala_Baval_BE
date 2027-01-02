from bson import ObjectId
from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.business.models import Business
from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import BlockedMember, MemberEnglish, MemberGujarati
from main.pagination import DefaultPagination
from main.translations import get_request_language, get_translations
from main.utils import get_full_media_url, get_thumbnail_url


def _filter_by_member_text(members, *, model, query: str, include_location_and_email: bool = False):
    """Filter member queryset across English and Gujarati name, father_name, surname, and phone fields."""
    text_q = (
        Q(name__icontains=query)
        | Q(father_name__icontains=query)
        | Q(surname__icontains=query)
        | Q(mobile_number__icontains=query)
    )
    cross_q = text_q
    if include_location_and_email:
        text_q = text_q | (
            Q(email__icontains=query)
            | Q(area__name__icontains=query)
            | Q(district__name__icontains=query)
            | Q(sub_district__name__icontains=query)
        )

    if model == MemberEnglish:
        matched_en_ids = list(
            MemberGujarati.objects.filter(cross_q, is_deleted=False, is_approved=True).values_list(
                "member_id", flat=True
            )
        )
        return members.filter(text_q | Q(id__in=matched_en_ids)) if matched_en_ids else members.filter(text_q)

    matched_en_ids = list(
        MemberEnglish.objects.filter(cross_q, is_deleted=False, is_approved=True).values_list("id", flat=True)
    )
    return members.filter(text_q | Q(member_id__in=matched_en_ids)) if matched_en_ids else members.filter(text_q)


def _filter_by_surname(members, *, model, surname: str):
    """Filter member queryset by English or Gujarati surname."""
    surname_q = Q(surname__icontains=surname)
    if model == MemberEnglish:
        matched_en_ids = list(
            MemberGujarati.objects.filter(surname_q, is_deleted=False, is_approved=True).values_list(
                "member_id", flat=True
            )
        )
        return members.filter(surname_q | Q(id__in=matched_en_ids)) if matched_en_ids else members.filter(surname_q)

    matched_en_ids = list(
        MemberEnglish.objects.filter(surname_q, is_deleted=False, is_approved=True).values_list("id", flat=True)
    )
    return members.filter(surname_q | Q(member_id__in=matched_en_ids)) if matched_en_ids else members.filter(surname_q)


def _filter_by_business(members, *, model, category: str, sub_category: str, business: str):
    """Filter member queryset to owners of approved active businesses matching category/sub_category."""
    if sub_category:
        if not ObjectId.is_valid(sub_category):
            return members.none()
        biz_filter = Q(business_sub_category_id=sub_category)
    elif category:
        if not ObjectId.is_valid(category):
            return members.none()
        biz_filter = Q(business_type_id=category)
    elif business:
        if not ObjectId.is_valid(business):
            return members.none()
        biz_filter = Q(business_sub_category_id=business) | Q(business_type_id=business)
    else:
        return members

    owner_field = "member_guj_id" if model == MemberGujarati else "member_id"
    matching_member_ids = list(
        set(
            Business.objects.filter(
                biz_filter,
                is_deleted=False,
                status=True,
                approval_status=Business.ApprovalStatus.APPROVED,
            ).values_list(owner_field, flat=True)
        )
    )
    if not matching_member_ids:
        return members.none()
    return members.filter(id__in=matching_member_ids)


class ListMembersView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    pagination_class = DefaultPagination

    @extend_schema(
        parameters=[
            OpenApiParameter("village_id", str, OpenApiParameter.QUERY, required=False, description="Village/Area ID"),
            OpenApiParameter("district_id", str, OpenApiParameter.QUERY, required=False, description="District ID"),
            OpenApiParameter("sub_district_id", str, OpenApiParameter.QUERY, required=False, description="Sub-District ID"),
            OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False, description="Search keyword"),
            OpenApiParameter("village", str, OpenApiParameter.QUERY, required=False, description="Village name or ID"),
            OpenApiParameter("name", str, OpenApiParameter.QUERY, required=False, description="Member name/father/surname/phone query"),
            OpenApiParameter("surname", str, OpenApiParameter.QUERY, required=False, description="Member surname filter"),
            OpenApiParameter("category", str, OpenApiParameter.QUERY, required=False, description="Business category ID"),
            OpenApiParameter("sub_category", str, OpenApiParameter.QUERY, required=False, description="Business sub-category ID"),
            OpenApiParameter("business", str, OpenApiParameter.QUERY, required=False, description="Business sub-category or category ID"),
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        language = get_request_language(request)
        village_param = request.GET.get("village_id") or request.GET.get("village")
        district_param = request.GET.get("district_id") or request.GET.get("district")
        sub_district_param = request.GET.get("sub_district_id") or request.GET.get("sub_district")
        search = (request.GET.get("search") or "").strip()
        name = (request.GET.get("name") or "").strip()
        surname = (request.GET.get("surname") or "").strip()
        category = (request.GET.get("category") or "").strip()
        sub_category = (request.GET.get("sub_category") or "").strip()
        business = (request.GET.get("business") or "").strip()

        model = MemberGujarati if language == "gu" else MemberEnglish
        blocked_ids = list(BlockedMember.objects.filter(blocker=request.user).values_list("blocked_id", flat=True))
        blocker_ids = list(BlockedMember.objects.filter(blocked=request.user).values_list("blocker_id", flat=True))
        hidden_ids = list(set(blocked_ids) | set(blocker_ids))

        base_only = [
            "id",
            "profile_image",
            "name",
            "father_name",
            "surname",
            "area__name",
            "district__name",
            "sub_district__name",
        ]
        if model == MemberGujarati:
            members = (
                model.objects.select_related("area", "district", "sub_district", "member")
                .only(*base_only, "member_id", "member__profile_image")
                .filter(is_deleted=False, is_approved=True)
            )
        else:
            members = (
                model.objects.select_related("area", "district", "sub_district")
                .only(*base_only)
                .filter(is_deleted=False, is_approved=True)
            )
        if hidden_ids:
            if model == MemberGujarati:
                members = members.exclude(member_id__in=hidden_ids)
            else:
                members = members.exclude(id__in=hidden_ids)

        if village_param:
            if ObjectId.is_valid(str(village_param)):
                members = members.filter(area__id=village_param)
            else:
                members = members.filter(area__name__icontains=village_param)

        if district_param:
            if ObjectId.is_valid(str(district_param)):
                members = members.filter(district__id=district_param)
            else:
                members = members.filter(district__name__icontains=district_param)

        if sub_district_param:
            if ObjectId.is_valid(str(sub_district_param)):
                members = members.filter(sub_district__id=sub_district_param)
            else:
                members = members.filter(sub_district__name__icontains=sub_district_param)

        if search:
            members = _filter_by_member_text(members, model=model, query=search, include_location_and_email=True)

        if name:
            members = _filter_by_member_text(members, model=model, query=name)

        if surname:
            members = _filter_by_surname(members, model=model, surname=surname)

        members = _filter_by_business(
            members,
            model=model,
            category=category,
            sub_category=sub_category,
            business=business,
        )

        members = members.order_by("-id")

        paginator = self.pagination_class()
        paginated_members = paginator.paginate_queryset(members, request) or []

        gu_by_en_id = {}
        if model == MemberEnglish and paginated_members:
            gu_by_en_id = {
                g.member_id: g
                for g in MemberGujarati.objects.select_related("area")
                .only("id", "member_id", "name", "father_name", "surname", "profile_image", "area__name")
                .filter(member_id__in=[m.id for m in paginated_members], is_deleted=False)
            }

        data = []
        for m in paginated_members:
            gu = m if model == MemberGujarati else gu_by_en_id.get(m.id)
            img = m.profile_image or (
                m.member.profile_image if (model == MemberGujarati and m.member) else (gu.profile_image if gu else None)
            )
            village_name = m.area.name if m.area else ""
            data.append(
                {
                    "id": m.id,
                    "profile_image": get_full_media_url(img, request),
                    "profile_image_thumb": get_thumbnail_url(img, (128, 128), request),
                    "name": " ".join(part for part in (m.name, m.father_name, m.surname) if part),
                    "father_name": m.father_name,
                    "surname": m.surname,
                    "guj_name": gu.name if gu else "",
                    "guj_father_name": gu.father_name if gu else "",
                    "guj_surname": gu.surname if gu else "",
                    "guj_village": gu.area.name if (gu and gu.area) else village_name,
                    "village": village_name,
                    "sub_division": m.sub_district.name if m.sub_district else "",
                    "district": m.district.name if m.district else "",
                }
            )

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("users_details_fetched", "User details fetched successfully"),
                "users_data": data,
            }
        )

