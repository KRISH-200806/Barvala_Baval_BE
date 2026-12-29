from django.contrib import admin

from apps.events.models import Announcements, FunctionSchedule, Gallery, GalleryImage, Notification

admin.site.register(FunctionSchedule)
admin.site.register(Gallery)
admin.site.register(GalleryImage)
admin.site.register(Notification)
admin.site.register(Announcements)
