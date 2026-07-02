from django.contrib import admin

from .models import AttendanceRecord, Enrollment, Grade, GradeChangeLog


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "course", "semester", "status", "selected_at")
    list_filter = ("semester", "status")


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "course", "semester", "total_score", "audit_status", "grading_teacher")
    list_filter = ("semester", "audit_status")


@admin.register(GradeChangeLog)
class GradeChangeLogAdmin(admin.ModelAdmin):
    list_display = ("id", "grade", "modified_by", "changed_at")


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "schedule", "student", "attendance_date", "status", "recorded_by")
    list_filter = ("status", "attendance_date")
