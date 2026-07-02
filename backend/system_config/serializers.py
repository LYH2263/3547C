from rest_framework import serializers

from .models import OperationLog, RolePermission


class RolePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RolePermission
        fields = [
            "id",
            "role",
            "module_name",
            "can_view",
            "can_create",
            "can_update",
            "can_delete",
            "can_export",
            "updated_at",
        ]


class OperationLogSerializer(serializers.ModelSerializer):
    operator_name = serializers.CharField(source="operator.first_name", read_only=True)

    class Meta:
        model = OperationLog
        fields = [
            "id",
            "operator",
            "operator_name",
            "module_name",
            "action",
            "target_id",
            "detail",
            "created_at",
        ]
