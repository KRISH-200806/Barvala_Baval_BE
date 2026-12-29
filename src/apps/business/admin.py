from django.contrib import admin

from apps.business.models import Business, BusinessReport, MainCategory, SubCategory

admin.site.register(MainCategory)
admin.site.register(SubCategory)
admin.site.register(Business)


@admin.register(BusinessReport)
class BusinessReportAdmin(admin.ModelAdmin):
    list_display = ("id", "business", "reporter", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("business__business_name", "reporter__name", "reporter__surname", "reason")
    readonly_fields = ("created_at",)

