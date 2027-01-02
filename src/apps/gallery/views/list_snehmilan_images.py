from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.gallery.models import SnehmilanAsset, SnehmilanYear
from main.pagination import DefaultPagination
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


class ListSnehmilanImagesView(APIView):
    pagination_class = DefaultPagination

    @extend_schema(parameters=[OpenApiParameter("year", str, OpenApiParameter.QUERY, required=False)])
    def get(self, request):
        translations = get_translations(request)
        year = request.query_params.get("year")

        paginator = self.pagination_class()
        if year:
            year_obj = SnehmilanYear.objects.filter(year=year).first()
            if not year_obj:
                return api_response(
                    ok=False, message=translations.get("year_not_found", "Year not found."), http_code=400
                )
            qs = year_obj.assets.only("id", "url").order_by("-id")
            paginated_assets = paginator.paginate_queryset(qs, request)
            data = [
                {"url": get_full_media_url(asset.url, request)}
                for asset in (paginated_assets if paginated_assets is not None else [])
            ]
        else:
            qs = SnehmilanAsset.objects.select_related("year").only("id", "url", "year__year").order_by("-id")
            paginated_assets = paginator.paginate_queryset(qs, request)
            data = [
                {"title": asset.year.year, "image": get_full_media_url(asset.url, request)}
                for asset in (paginated_assets if paginated_assets is not None else [])
            ]

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get("image_fetched", "Image fetched successfully"),
                "data": data,
            }
        )
