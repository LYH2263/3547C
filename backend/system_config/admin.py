from django.contrib import admin

from .models import OperationLog, RolePermission


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ("id", "role", "module_name", "can_view", "can_create", "can_update", "can_delete", "can_export")
    list_filter = ("role", "module_name")


@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ("id", "module_name", "action", "target_id", "operator", "created_at")
    list_filter = ("module_name", "action")
    search_fields = ("target_id", "detail")
