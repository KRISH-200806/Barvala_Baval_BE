from django.contrib import admin

from apps.members.models import BetaVersion, MemberEnglish, MemberGujarati


@admin.register(BetaVersion)
class AppVersionAdmin(admin.ModelAdmin):
    list_display = ("platform", "version_number", "is_mandatory", "updated_at")
    list_editable = ("version_number", "is_mandatory")
    list_filter = ("platform", "is_mandatory")
    search_fields = ("platform", "version_number")


admin.site.register(MemberEnglish)
admin.site.register(MemberGujarati)
