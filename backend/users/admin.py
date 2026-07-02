from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import LoginLog, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "业务信息",
            {
                "fields": (
                    "role",
                    "employee_or_student_id",
                    "department",
                    "major",
                    "class_group",
                    "phone",
                    "gender",
                    "birth_date",
                )
            },
        ),
    )
    list_display = (
        "username",
        "first_name",
        "role",
        "employee_or_student_id",
        "department",
        "major",
        "class_group",
        "is_active",
    )
    list_filter = ("role", "department", "major", "class_group", "is_active")
    search_fields = ("username", "first_name", "employee_or_student_id")


@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ("id", "username", "is_success", "ip_address", "created_at")
    list_filter = ("is_success",)
    search_fields = ("username", "ip_address")
