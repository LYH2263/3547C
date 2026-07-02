from django.db import models


class RolePermission(models.Model):
    role = models.CharField(max_length=32)
    module_name = models.CharField(max_length=64)
    can_view = models.BooleanField(default=True)
    can_create = models.BooleanField(default=False)
    can_update = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    can_export = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["role", "module_name"]
        unique_together = ("role", "module_name")


class OperationLog(models.Model):
    operator = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        related_name="operation_logs",
        null=True,
        blank=True,
    )
    module_name = models.CharField(max_length=64)
    action = models.CharField(max_length=64)
    target_id = models.CharField(max_length=64, blank=True, default="")
    detail = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["module_name", "action"]),
            models.Index(fields=["created_at"]),
        ]
