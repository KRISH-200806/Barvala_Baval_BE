from bson import ObjectId
from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.business.models import Business
from main.pagination import DefaultPagination
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url, get_thumbnail_url


class ListBusinessAdvertisementsView(APIView):
    pagination_class = DefaultPagination

    @extend_schema(
        parameters=[
            OpenApiParameter("category_id", str, OpenApiParameter.QUERY, required=False, description="Category ID"),
            OpenApiParameter("sub_category_id", str, OpenApiParameter.QUERY, required=False, description="Sub-Category ID"),
            OpenApiParameter("village_id", str, OpenApiParameter.QUERY, required=False, description="Village/Area ID"),
            OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False, description="Search keyword"),
            OpenApiParameter("user_id", str, OpenApiParameter.QUERY, required=False, description="User/Member ID"),
            OpenApiParameter("name", str, OpenApiParameter.QUERY, required=False, description="Member Name"),
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        language = request.GET.get("language", "en")
        category_id = request.GET.get("category_id") or request.GET.get("category") or request.GET.get("business")
        sub_category_id = request.GET.get("sub_category_id") or request.GET.get("sub_category")
        village_id = request.GET.get("village_id") or request.GET.get("village")
        search = request.GET.get("search")
        member_id = request.GET.get("user_id")
        name = request.GET.get("name")

        for param_name, param_val in (
            ("category_id", category_id),
            ("sub_category_id", sub_category_id),
            ("village_id", village_id),
            ("user_id", member_id),
        ):
            if param_val and not ObjectId.is_valid(str(param_val)):
                return api_response(
                    ok=False,
                    message=f"Invalid {param_name}. Must be a valid ObjectId.",
                    http_code=400,
                )

        advertisements = (
            Business.objects.select_related(
                "member", "member__area", "member_guj", "member_guj__area", "business_type", "business_sub_category"
            )
            .only(
                "id",
                "business_name",
                "business_address",
                "phone_number",
                "whatsapp_number",
                "business_banner",
                "business_type__name",
                "business_sub_category__name",
                "member__name",
                "member__mobile_number",
                "member__profile_image",
                "member__area__name",
                "member_guj__name",
                "member_guj__area__name",
            )
            .filter(is_deleted=False, approval_status=Business.ApprovalStatus.APPROVED)
        )

        if category_id:
            advertisements = advertisements.filter(business_type__id=category_id)

        if sub_category_id:
            advertisements = advertisements.filter(business_sub_category__id=sub_category_id)

        if village_id:
            advertisements = advertisements.filter(Q(member__area__id=village_id) | Q(member_guj__area__id=village_id))

        if search:
            search_query = (
                Q(business_name__icontains=search)
                | Q(business_address__icontains=search)
                | Q(phone_number__icontains=search)
                | Q(whatsapp_number__icontains=search)
                | Q(member__name__icontains=search)
                | Q(member_guj__name__icontains=search)
                | Q(business_type__name__icontains=search)
                | Q(business_sub_category__name__icontains=search)
                | Q(member__area__name__icontains=search)
                | Q(member_guj__area__name__icontains=search)
            )
            advertisements = advertisements.filter(search_query)

        if member_id:
            advertisements = advertisements.filter(Q(member__id=member_id))

        if name:
            if language == "gu":
                advertisements = advertisements.filter(Q(member_guj__name__icontains=name))
            else:
                advertisements = advertisements.filter(Q(member__name__icontains=name))

        advertisements = advertisements.order_by("-id")

        paginator = self.pagination_class()
        paginated_ads = paginator.paginate_queryset(advertisements, request)

        paginated_data = [
            {
                "id": ad.id,
                "name": ad.member_guj.name if language == "gu" else ad.member.name,
                "village": ad.member.area.name if ad.member and ad.member.area else "",
                "user_mobile": ad.member.mobile_number if ad.member else "",
                "profile": get_full_media_url(ad.member.profile_image if ad.member else None, request),
                "profile_thumb": get_thumbnail_url(ad.member.profile_image if ad.member else None, (128, 128), request),
                "business_name": ad.business_name,
                "address": ad.business_address,
                "category": ad.business_type.name if ad.business_type else "",
                "sub_category": ad.business_sub_category.name if ad.business_sub_category else "",
                "phone": ad.phone_number,
                "whatsapp": ad.whatsapp_number,
                "banner": get_full_media_url(ad.business_banner, request),
                "banner_thumb": get_thumbnail_url(ad.business_banner, (512, 512), request),
            }
            for ad in (paginated_ads if paginated_ads is not None else [])
        ]

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get(
                    "business_advertisement_fetched_successfully", "Business Advertisement fetched successfully"
                ),
                "advertisements": paginated_data,
            }
        )



