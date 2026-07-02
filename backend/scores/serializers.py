from django.db.models import Sum
from rest_framework import serializers

from courses.models import Course, TeachingSchedule
from users.models import User

from .models import AttendanceRecord, Enrollment, Grade, GradeChangeLog


class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.first_name", read_only=True)
    course_name = serializers.CharField(source="course.name", read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "student_name",
            "course",
            "course_name",
            "semester",
            "status",
            "selected_at",
            "updated_at",
        ]
        extra_kwargs = {
            "student": {"required": False},
        }
        validators = []

    def validate(self, attrs):
        student = attrs.get("student", getattr(self.instance, "student", None))
        course = attrs.get("course", getattr(self.instance, "course", None))
        semester = attrs.get("semester", getattr(self.instance, "semester", None))

        if not student:
            request = self.context.get("request")
            if request and request.user.is_authenticated and request.user.role == User.ROLE_STUDENT:
                student = request.user
                attrs["student"] = student

        if student and student.role != User.ROLE_STUDENT:
            raise serializers.ValidationError("选课对象必须为学生")
        if course and course.status != Course.STATUS_ENABLED:
            raise serializers.ValidationError("课程未启用，无法选课")

        if student and course and semester:
            exists_qs = Enrollment.objects.filter(student=student, course=course, semester=semester)
            if self.instance:
                exists_qs = exists_qs.exclude(id=self.instance.id)
            if exists_qs.exists():
                raise serializers.ValidationError("该学期该课程已存在选课记录")

        if student and semester:
            credits = (
                Enrollment.objects.filter(
                    student=student,
                    semester=semester,
                    status=Enrollment.STATUS_SELECTED,
                )
                .exclude(id=getattr(self.instance, "id", None))
                .aggregate(total=Sum("course__credits"))
                .get("total")
                or 0
            )
            if course and credits + course.credits > 30:
                raise serializers.ValidationError("同学期选课总学分不能超过 30")

        return attrs


class GradeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.first_name", read_only=True)
    course_name = serializers.CharField(source="course.name", read_only=True)
    teacher_name = serializers.CharField(source="grading_teacher.first_name", read_only=True)

    class Meta:
        model = Grade
        fields = [
            "id",
            "enrollment",
            "student",
            "student_name",
            "course",
            "course_name",
            "semester",
            "regular_score",
            "final_score",
            "total_score",
            "grading_teacher",
            "teacher_name",
            "audit_status",
            "audit_note",
            "recorded_at",
            "updated_at",
        ]
        read_only_fields = ["total_score", "recorded_at", "updated_at"]

    def validate_regular_score(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("平时成绩必须在 0-100")
        return value

    def validate_final_score(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("期末成绩必须在 0-100")
        return value

    def validate(self, attrs):
        enrollment = attrs.get("enrollment", getattr(self.instance, "enrollment", None))
        student = attrs.get("student", getattr(self.instance, "student", None))
        course = attrs.get("course", getattr(self.instance, "course", None))
        semester = attrs.get("semester", getattr(self.instance, "semester", None))

        if enrollment:
            if student and enrollment.student_id != student.id:
                raise serializers.ValidationError("成绩学生与选课记录不匹配")
            if course and enrollment.course_id != course.id:
                raise serializers.ValidationError("成绩课程与选课记录不匹配")
            if semester and enrollment.semester != semester:
                raise serializers.ValidationError("成绩学期与选课记录不匹配")

        return attrs


class GradeAuditSerializer(serializers.Serializer):
    audit_status = serializers.ChoiceField(choices=[Grade.AUDIT_APPROVED, Grade.AUDIT_REJECTED])
    audit_note = serializers.CharField(required=False, allow_blank=True, max_length=255)


class GradeChangeLogSerializer(serializers.ModelSerializer):
    modified_by_name = serializers.CharField(source="modified_by.first_name", read_only=True)

    class Meta:
        model = GradeChangeLog
        fields = [
            "id",
            "grade",
            "modified_by",
            "modified_by_name",
            "before_regular",
            "before_final",
            "before_total",
            "after_regular",
            "after_final",
            "after_total",
            "reason",
            "changed_at",
        ]


class AttendanceRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.first_name", read_only=True)
    teacher_name = serializers.CharField(source="recorded_by.first_name", read_only=True)
    schedule_text = serializers.CharField(source="schedule.course.name", read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = [
            "id",
            "schedule",
            "schedule_text",
            "student",
            "student_name",
            "attendance_date",
            "status",
            "recorded_by",
            "teacher_name",
            "remark",
            "created_at",
        ]
        read_only_fields = ["recorded_by"]

    def validate(self, attrs):
        schedule = attrs.get("schedule", getattr(self.instance, "schedule", None))
        student = attrs.get("student", getattr(self.instance, "student", None))

        if student and student.role != User.ROLE_STUDENT:
            raise serializers.ValidationError("考勤对象必须为学生")
        if schedule and student and student.class_group_id != schedule.class_group_id:
            raise serializers.ValidationError("该学生不属于排课班级")

        return attrs


class TimetableSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(source="course.name", read_only=True)
    teacher_name = serializers.CharField(source="teacher.first_name", read_only=True)
    class_name = serializers.CharField(source="class_group.name", read_only=True)

    class Meta:
        model = TeachingSchedule
        fields = [
            "id",
            "course_name",
            "teacher_name",
            "class_name",
            "semester",
            "weekday",
            "section",
            "classroom",
            "week_range",
        ]
