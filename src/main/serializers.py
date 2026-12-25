from bson import ObjectId
from django_mongodb_backend.fields import ObjectIdAutoField, ObjectIdField as MongoObjectIdField
from rest_framework import serializers


class ObjectIdField(serializers.Field):
    """Serializer field for MongoDB ObjectId values represented as 24-char hex strings."""

    default_error_messages = {
        "invalid": "Must be a valid ObjectId.",
    }

    def to_representation(self, value):
        if value is None:
            return None
        return str(value)

    def to_internal_value(self, data):
        if isinstance(data, ObjectId):
            return str(data)
        if not isinstance(data, str) or not ObjectId.is_valid(data):
            self.fail("invalid")
        return data


class ObjectIdOrIntField(ObjectIdField):
    """Accepts either a MongoDB ObjectId string or a positive legacy integer ID."""

    def to_internal_value(self, data):
        if isinstance(data, int) and not isinstance(data, bool) and data >= 1:
            return str(data)
        if isinstance(data, str) and data.isdigit() and int(data) >= 1:
            return data
        return super().to_internal_value(data)


serializers.ModelSerializer.serializer_field_mapping[ObjectIdAutoField] = ObjectIdField
serializers.ModelSerializer.serializer_field_mapping[MongoObjectIdField] = ObjectIdField


class BaseSerializer(serializers.Serializer):
    """Shared base for request/response serializers across apps."""
    pass


class BaseModelSerializer(serializers.ModelSerializer):
    """Shared base for model-backed serializers across apps."""
    pass
