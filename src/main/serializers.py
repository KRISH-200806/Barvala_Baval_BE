from rest_framework import serializers


class BaseSerializer(serializers.Serializer):
    """Shared base for request/response serializers across apps."""
    pass


class BaseModelSerializer(serializers.ModelSerializer):
    """Shared base for model-backed serializers across apps."""
    pass
