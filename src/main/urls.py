from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    # Superseded by templates/PrivacyPolicy.html below.
    # path("privacy-policy/", TemplateView.as_view(template_name="privacy_policy.html"), name="privacy-policy"),
    path("privacy-policy/", TemplateView.as_view(template_name="PrivacyPolicy.html"), name="privacy-policy"),
    path("terms-and-conditions/", TemplateView.as_view(template_name="TermsCondition.html"), name="terms-and-conditions"),
    path("api/users/", include("apps.users.urls")),
    path("api/geography/", include("apps.geography.urls")),
    path("api/members/", include("apps.members.urls")),
    path("api/business/", include("apps.business.urls")),
    path("api/events/", include("apps.events.urls")),
    path("api/gallery/", include("apps.gallery.urls")),
    path("api/results/", include("apps.results.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

def serve_media(request, path):
    return serve(request, path, document_root=settings.MEDIA_ROOT)


urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", serve_media),
    re_path(r"^api/media/(?P<path>.*)$", serve_media),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

