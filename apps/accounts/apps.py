from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.accounts'
    verbose_name = 'Cuentas y Usuarios'

    def ready(self):
        # Patch DRF to handle MongoDB ObjectId values globally.
        from bson import ObjectId
        from django_mongodb_backend.fields import ObjectIdAutoField
        from rest_framework import serializers
        from rest_framework.relations import PrimaryKeyRelatedField
        from rest_framework.utils.encoders import JSONEncoder

        # 1) Map ObjectIdAutoField → CharField so ModelSerializer 'id'
        #    fields are serialized as strings instead of IntegerField.
        serializers.ModelSerializer.serializer_field_mapping[ObjectIdAutoField] = serializers.CharField

        # 2) Patch PrimaryKeyRelatedField so FK fields return str(ObjectId)
        #    instead of raw ObjectId instances.
        _orig_pk_to_repr = PrimaryKeyRelatedField.to_representation

        def _pk_to_representation(self, value):
            result = _orig_pk_to_repr(self, value)
            if isinstance(result, ObjectId):
                return str(result)
            return result

        PrimaryKeyRelatedField.to_representation = _pk_to_representation

        # 3) Safety net: patch DRF's JSON encoder to handle any ObjectId
        #    that leaks through custom serializer methods / annotations.
        _orig_default = JSONEncoder.default

        def _json_default(self, obj):
            if isinstance(obj, ObjectId):
                return str(obj)
            return _orig_default(self, obj)

        JSONEncoder.default = _json_default