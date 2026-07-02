from django.contrib import admin

from .models import ClassGroup, Department, Major


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "leader", "created_at")
    search_fields = ("name",)


@admin.register(Major)
class MajorAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "department", "code", "schooling_years")
    list_filter = ("department",)
    search_fields = ("name", "code")


@admin.register(ClassGroup)
class ClassGroupAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "major", "counselor", "enrollment_year")
    list_filter = ("major", "enrollment_year")
    search_fields = ("name",)
