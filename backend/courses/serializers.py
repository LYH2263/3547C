from rest_framework import serializers

from users.models import User

from .models import Course, CourseMaterial, TeacherCourseAssignment, TeachingSchedule


class CourseSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "name",
            "code",
            "department",
            "department_name",
            "credits",
            "periods",
            "course_type",
            "semester",
            "status",
            "created_at",
        ]


class TeacherCourseAssignmentSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.first_name", read_only=True)
    course_name = serializers.CharField(source="course.name", read_only=True)

    class Meta:
        model = TeacherCourseAssignment
        fields = ["id", "teacher", "teacher_name", "course", "course_name", "created_by", "created_at"]
        read_only_fields = ["created_by"]

    def validate(self, attrs):
        teacher = attrs.get("teacher", getattr(self.instance, "teacher", None))
        if not teacher or teacher.role != User.ROLE_TEACHER:
            raise serializers.ValidationError("授课人必须是教师角色")
        return attrs


class TeachingScheduleSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(source="course.name", read_only=True)
    teacher_name = serializers.CharField(source="teacher.first_name", read_only=True)
    class_name = serializers.CharField(source="class_group.name", read_only=True)

    class Meta:
        model = TeachingSchedule
        fields = [
            "id",
            "course",
            "course_name",
            "teacher",
            "teacher_name",
            "class_group",
            "class_name",
            "semester",
            "weekday",
            "section",
            "classroom",
            "week_range",
            "created_at",
        ]

    def validate(self, attrs):
        teacher = attrs.get("teacher", getattr(self.instance, "teacher", None))
        semester = attrs.get("semester", getattr(self.instance, "semester", ""))
        weekday = attrs.get("weekday", getattr(self.instance, "weekday", None))
        section = attrs.get("section", getattr(self.instance, "section", ""))
        classroom = attrs.get("classroom", getattr(self.instance, "classroom", ""))
        week_range = attrs.get("week_range", getattr(self.instance, "week_range", ""))

        if not teacher or teacher.role != User.ROLE_TEACHER:
            raise serializers.ValidationError("排课教师必须为教师角色")
        if weekday is None or weekday < 1 or weekday > 7:
            raise serializers.ValidationError("weekday 必须在 1-7 之间")

        queryset = TeachingSchedule.objects.filter(
            semester=semester,
            weekday=weekday,
            section=section,
            week_range=week_range,
        )
        if self.instance:
            queryset = queryset.exclude(id=self.instance.id)

        if queryset.filter(teacher=teacher).exists():
            raise serializers.ValidationError("同一教师同一时段已有排课")
        if queryset.filter(classroom=classroom).exists():
            raise serializers.ValidationError("同一教室同一时段已有排课")

        return attrs


class CourseMaterialSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.first_name", read_only=True)
    course_name = serializers.CharField(source="schedule.course.name", read_only=True)

    class Meta:
        model = CourseMaterial
        fields = [
            "id",
            "schedule",
            "course_name",
            "teacher",
            "teacher_name",
            "title",
            "file_url",
            "description",
            "uploaded_at",
        ]
        read_only_fields = ["teacher"]

    def validate(self, attrs):
        schedule = attrs.get("schedule", getattr(self.instance, "schedule", None))
        teacher = self.context["request"].user
        if teacher.role == User.ROLE_TEACHER and schedule and schedule.teacher_id != teacher.id:
            raise serializers.ValidationError("只能上传自己授课排课的资料")
        return attrs
