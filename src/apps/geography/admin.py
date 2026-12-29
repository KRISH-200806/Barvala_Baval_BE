from django.contrib import admin

from apps.geography.models import Area, District, SubDistrict

admin.site.register(District)
admin.site.register(SubDistrict)
admin.site.register(Area)
