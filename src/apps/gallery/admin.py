from django.contrib import admin

from apps.gallery.models import PublicFolder, PublicImage, SnehmilanAsset, SnehmilanYear

admin.site.register(PublicFolder)
admin.site.register(PublicImage)
admin.site.register(SnehmilanYear)
admin.site.register(SnehmilanAsset)
