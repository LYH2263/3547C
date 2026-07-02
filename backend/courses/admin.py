from django.contrib import admin

from .models import Course, CourseMaterial, TeacherCourseAssignment, TeachingSchedule


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "code", "department", "credits", "course_type", "semester", "status")
    list_filter = ("department", "course_type", "status", "semester")
    search_fields = ("name", "code")


@admin.register(TeacherCourseAssignment)
class TeacherCourseAssignmentAdmin(admin.ModelAdmin):
    list_display = ("id", "teacher", "course", "created_by", "created_at")
    list_filter = ("teacher", "course")


@admin.register(TeachingSchedule)
class TeachingScheduleAdmin(admin.ModelAdmin):
    list_display = ("id", "course", "teacher", "class_group", "semester", "weekday", "section", "classroom")
    list_filter = ("semester", "weekday", "teacher")


@admin.register(CourseMaterial)
class CourseMaterialAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "schedule", "teacher", "uploaded_at")
    list_filter = ("teacher",)
