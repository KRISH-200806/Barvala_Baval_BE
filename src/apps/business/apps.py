from django.apps import AppConfig


class BusinessConfig(AppConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"
    name = "apps.business"
    label = "business"
