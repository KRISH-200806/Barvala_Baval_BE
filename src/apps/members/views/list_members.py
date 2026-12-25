from bson import ObjectId
from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.business.models import Business
from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import BlockedMember, MemberEnglish, MemberGujarati
from main.pagination import DefaultPagination
from main.translations import get_translations
from main.utils import get_full_media_url, get_thumbnail_url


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
            OpenApiParameter("name", str, OpenApiParameter.QUERY, required=False, description="Member name"),
            OpenApiParameter("category", str, OpenApiParameter.QUERY, required=False, description="Business category ID"),
            OpenApiParameter("sub_category", str, OpenApiParameter.QUERY, required=False, description="Business sub-category ID"),
            OpenApiParameter("business", str, OpenApiParameter.QUERY, required=False, description="Business sub-category or category ID"),
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        language = request.GET.get("language", "en")
        village_param = request.GET.get("village_id") or request.GET.get("village")
        district_param = request.GET.get("district_id") or request.GET.get("district")
        sub_district_param = request.GET.get("sub_district_id") or request.GET.get("sub_district")
        search = request.GET.get("search")
        name = request.GET.get("name")
        category = (request.GET.get("category") or "").strip()
        sub_category = (request.GET.get("sub_category") or "").strip()
        business = (request.GET.get("business") or "").strip()

        model = MemberGujarati if language == "gu" else MemberEnglish
        blocked_ids = BlockedMember.objects.filter(blocker=request.user).values_list("blocked_id", flat=True)
        blocker_ids = BlockedMember.objects.filter(blocked=request.user).values_list("blocker_id", flat=True)

        if model == MemberGujarati:
            members = (
                model.objects.select_related("area", "district", "sub_district")
                .only("id", "profile_image", "name", "father_name", "surname", "area__name", "district__name", "sub_district__name")
                .filter(is_deleted=False, is_approved=True)
                .exclude(member_id__in=blocked_ids)
                .exclude(member_id__in=blocker_ids)
            )
        else:
            members = (
                model.objects.select_related("area", "district", "sub_district")
                .only("id", "profile_image", "name", "father_name", "surname", "area__name", "district__name", "sub_district__name")
                .filter(is_deleted=False, is_approved=True)
                .exclude(id__in=blocked_ids)
                .exclude(id__in=blocker_ids)
            )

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
            search_query = (
                Q(name__icontains=search)
                | Q(father_name__icontains=search)
                | Q(surname__icontains=search)
                | Q(mobile_number__icontains=search)
                | Q(email__icontains=search)
                | Q(area__name__icontains=search)
                | Q(district__name__icontains=search)
                | Q(sub_district__name__icontains=search)
            )
            members = members.filter(search_query)

        if name:
            members = members.filter(name__icontains=name)

        members = _filter_by_business(
            members,
            model=model,
            category=category,
            sub_category=sub_category,
            business=business,
        )

        members = members.order_by("-id")

        paginator = self.pagination_class()
        paginated_members = paginator.paginate_queryset(members, request)

        data = [
            {
                "id": m.id,
                "profile_image": get_full_media_url(m.profile_image, request),
                "profile_image_thumb": get_thumbnail_url(m.profile_image, (128, 128), request),
                "name": f"{m.name} {m.father_name} {m.surname}" if m.father_name else f"{m.surname} {m.name}",
                "village": m.area.name if m.area else "",
                "sub_division": m.sub_district.name if m.sub_district else "",
                "district": m.district.name if m.district else "",
            }
            for m in (paginated_members if paginated_members is not None else [])
        ]

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("users_details_fetched", "User details fetched successfully"),
                "users_data": data,
            }
        )

