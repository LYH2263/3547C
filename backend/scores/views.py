from decimal import Decimal

from django.db.models import Avg, Count, Q
from rest_framework import decorators, permissions, status, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from courses.models import TeacherCourseAssignment, TeachingSchedule
from system_config.services import log_operation
from system_config.utils import build_csv_response
from users.models import User
from users.permissions import IsStudent, IsSuperOrAcademicAdmin, IsTeacher

from .models import AttendanceRecord, Enrollment, Grade, GradeChangeLog
from .serializers import (
    AttendanceRecordSerializer,
    EnrollmentSerializer,
    GradeAuditSerializer,
    GradeChangeLogSerializer,
    GradeSerializer,
    TimetableSerializer,
)


def teacher_can_manage_grade(teacher: User, course_id: int) -> bool:
    if teacher.role not in [User.ROLE_TEACHER, User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN]:
        return False
    if teacher.role in [User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN]:
        return True
    return TeacherCourseAssignment.objects.filter(teacher=teacher, course_id=course_id).exists() or TeachingSchedule.objects.filter(
        teacher=teacher,
        course_id=course_id,
    ).exists()


class EnrollmentViewSet(viewsets.ModelViewSet):
    serializer_class = EnrollmentSerializer
    queryset = Enrollment.objects.select_related("student", "course")
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        semester = self.request.query_params.get("semester")
        status_value = self.request.query_params.get("status")

        if semester:
            queryset = queryset.filter(semester=semester)
        if status_value:
            queryset = queryset.filter(status=status_value)

        if user.role == User.ROLE_STUDENT:
            queryset = queryset.filter(student=user)
        elif user.role == User.ROLE_TEACHER:
            course_ids = TeachingSchedule.objects.filter(teacher=user).values_list("course_id", flat=True)
            queryset = queryset.filter(course_id__in=course_ids)
        elif user.role == User.ROLE_COUNSELOR:
            queryset = queryset.filter(student__class_group__counselor=user)

        return queryset

    def get_permissions(self):
        if self.action in ["create", "withdraw", "mine_timetable"]:
            return [permissions.IsAuthenticated()]
        if self.action in ["update", "partial_update", "destroy", "bulk_upsert"]:
            return [permissions.IsAuthenticated(), IsSuperOrAcademicAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        user = self.request.user
        student = serializer.validated_data.get("student")

        if user.role == User.ROLE_STUDENT:
            student = user
            serializer.validated_data["status"] = Enrollment.STATUS_SELECTED
        elif user.role in [User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN]:
            if not student:
                raise ValidationError("管理员录入选课时必须指定 student")
        else:
            raise PermissionDenied("当前角色无权选课")

        if student.role != User.ROLE_STUDENT:
            raise ValidationError("仅学生可选课")

        entity = serializer.save(student=student)
        log_operation(self.request.user, "enrollment", "create", entity.id, f"选课:{entity.course.name}")

    @decorators.action(detail=True, methods=["post"])
    def withdraw(self, request, pk=None):
        entity = self.get_object()
        user = request.user

        if user.role == User.ROLE_STUDENT and entity.student_id != user.id:
            raise PermissionDenied("只能退选自己的课程")
        if user.role not in [User.ROLE_STUDENT, User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN]:
            raise PermissionDenied("当前角色不能退选")

        entity.status = Enrollment.STATUS_DROPPED
        entity.save(update_fields=["status", "updated_at"])
        log_operation(request.user, "enrollment", "withdraw", entity.id, f"退选:{entity.course.name}")
        return Response(EnrollmentSerializer(entity).data)

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.student.first_name,
                item.student.employee_or_student_id or "",
                item.course.name,
                item.course.code,
                item.semester,
                item.get_status_display(),
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "enrollments.csv",
            ["ID", "学生", "学号", "课程", "课程代码", "学期", "状态"],
            rows,
        )

    @decorators.action(detail=False, methods=["get"])
    def mine_timetable(self, request):
        user = request.user
        semester = request.query_params.get("semester")
        week = request.query_params.get("week")

        if user.role == User.ROLE_STUDENT:
            if not user.class_group_id:
                return Response([], status=status.HTTP_200_OK)
            queryset = TeachingSchedule.objects.filter(class_group_id=user.class_group_id)
        elif user.role == User.ROLE_COUNSELOR:
            queryset = TeachingSchedule.objects.filter(class_group__counselor=user)
        else:
            raise PermissionDenied("当前角色不能查看此课表")

        if semester:
            queryset = queryset.filter(semester=semester)
        if week:
            queryset = queryset.filter(week_range__icontains=str(week))

        return Response(TimetableSerializer(queryset, many=True).data)


class GradeViewSet(viewsets.ModelViewSet):
    serializer_class = GradeSerializer
    queryset = Grade.objects.select_related("student", "course", "enrollment", "grading_teacher")
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        semester = self.request.query_params.get("semester")
        course_id = self.request.query_params.get("course")
        audit_status = self.request.query_params.get("audit_status")

        if semester:
            queryset = queryset.filter(semester=semester)
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        if audit_status:
            queryset = queryset.filter(audit_status=audit_status)

        if user.role == User.ROLE_STUDENT:
            queryset = queryset.filter(student=user)
        elif user.role == User.ROLE_TEACHER:
            queryset = queryset.filter(course__schedules__teacher=user).distinct()
        elif user.role == User.ROLE_COUNSELOR:
            queryset = queryset.filter(student__class_group__counselor=user)

        return queryset

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update"]:
            return [permissions.IsAuthenticated()]
        if self.action in ["destroy", "audit"]:
            return [permissions.IsAuthenticated(), IsSuperOrAcademicAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        user = self.request.user
        course = serializer.validated_data["course"]

        if not teacher_can_manage_grade(user, course.id):
            raise PermissionDenied("仅授课教师或管理员可录入成绩")

        entity = serializer.save(grading_teacher=user, audit_status=Grade.AUDIT_PENDING)
        log_operation(user, "grade", "create", entity.id, f"录入成绩:{entity.student.first_name}-{entity.course.name}")

    def perform_update(self, serializer):
        user = self.request.user
        instance = self.get_object()

        if not teacher_can_manage_grade(user, instance.course_id):
            raise PermissionDenied("仅授课教师或管理员可修改成绩")

        before_regular = instance.regular_score
        before_final = instance.final_score
        before_total = instance.total_score

        entity = serializer.save(grading_teacher=user, audit_status=Grade.AUDIT_PENDING)

        GradeChangeLog.objects.create(
            grade=entity,
            modified_by=user,
            before_regular=before_regular,
            before_final=before_final,
            before_total=before_total,
            after_regular=entity.regular_score,
            after_final=entity.final_score,
            after_total=entity.total_score,
            reason="教师更新成绩",
        )
        log_operation(user, "grade", "update", entity.id, f"更新成绩:{entity.student.first_name}-{entity.course.name}")

    @decorators.action(detail=True, methods=["post"])
    def audit(self, request, pk=None):
        grade = self.get_object()
        serializer = GradeAuditSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        grade.audit_status = serializer.validated_data["audit_status"]
        grade.audit_note = serializer.validated_data.get("audit_note", "")
        grade.save(update_fields=["audit_status", "audit_note", "updated_at"])

        log_operation(request.user, "grade", "audit", grade.id, f"审核状态:{grade.audit_status}")
        return Response(GradeSerializer(grade).data)

    @decorators.action(detail=True, methods=["get"])
    def change_logs(self, request, pk=None):
        grade = self.get_object()
        queryset = grade.change_logs.select_related("modified_by").all()
        return Response(GradeChangeLogSerializer(queryset, many=True).data)

    @decorators.action(detail=False, methods=["get"])
    def analysis(self, request):
        user = request.user
        semester = request.query_params.get("semester")

        queryset = self.get_queryset()
        if semester:
            queryset = queryset.filter(semester=semester)

        if user.role == User.ROLE_STUDENT:
            base = queryset.filter(student=user)
        elif user.role in [User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN, User.ROLE_COUNSELOR, User.ROLE_TEACHER]:
            base = queryset
        else:
            raise PermissionDenied("当前角色不能查看分析")

        stats = base.aggregate(avg_score=Avg("total_score"), course_count=Count("id"))
        pass_count = base.filter(total_score__gte=Decimal("60")).count()
        top_courses = (
            base.values("course__name")
            .annotate(avg=Avg("total_score"), count=Count("id"))
            .order_by("-avg")[:5]
        )

        return Response(
            {
                "avg_score": round(float(stats.get("avg_score") or 0), 2),
                "course_count": stats.get("course_count") or 0,
                "pass_count": pass_count,
                "pass_rate": round(pass_count / (stats.get("course_count") or 1) * 100, 2),
                "top_courses": list(top_courses),
            }
        )

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.student.first_name,
                item.student.employee_or_student_id or "",
                item.course.name,
                item.semester,
                str(item.regular_score),
                str(item.final_score),
                str(item.total_score),
                item.get_audit_status_display(),
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "grades.csv",
            ["ID", "学生", "学号", "课程", "学期", "平时", "期末", "总评", "审核状态"],
            rows,
        )


class AttendanceRecordViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceRecordSerializer
    queryset = AttendanceRecord.objects.select_related("schedule", "student", "recorded_by", "schedule__course")
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        schedule_id = self.request.query_params.get("schedule")
        student_id = self.request.query_params.get("student")

        if schedule_id:
            queryset = queryset.filter(schedule_id=schedule_id)
        if student_id:
            queryset = queryset.filter(student_id=student_id)

        if user.role == User.ROLE_STUDENT:
            queryset = queryset.filter(student=user)
        elif user.role == User.ROLE_TEACHER:
            queryset = queryset.filter(schedule__teacher=user)
        elif user.role == User.ROLE_COUNSELOR:
            queryset = queryset.filter(student__class_group__counselor=user)

        return queryset

    def _check_permission(self, schedule):
        user = self.request.user
        if user.role in [User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN]:
            return
        if user.role == User.ROLE_TEACHER and schedule.teacher_id == user.id:
            return
        raise PermissionDenied("当前角色不能维护该排课考勤")

    def perform_create(self, serializer):
        schedule = serializer.validated_data["schedule"]
        self._check_permission(schedule)
        entity = serializer.save(recorded_by=self.request.user)
        log_operation(self.request.user, "attendance", "create", entity.id, f"录入考勤:{entity.student.first_name}")

    def perform_update(self, serializer):
        schedule = serializer.validated_data.get("schedule", self.get_object().schedule)
        self._check_permission(schedule)
        entity = serializer.save(recorded_by=self.request.user)
        log_operation(self.request.user, "attendance", "update", entity.id, f"更新考勤:{entity.student.first_name}")

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.schedule.course.name,
                item.student.first_name,
                item.attendance_date.isoformat(),
                item.get_status_display(),
                item.recorded_by.first_name if item.recorded_by else "",
                item.remark,
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "attendance.csv",
            ["ID", "课程", "学生", "日期", "状态", "记录教师", "备注"],
            rows,
        )
