from django.apps import AppConfig


class GeographyConfig(AppConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"
    name = "apps.geography"
    label = "geography"
