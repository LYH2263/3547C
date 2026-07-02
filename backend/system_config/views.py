import json

from django.db import transaction
from django.db.models import Count
from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from courses.models import Course, CourseMaterial, TeacherCourseAssignment, TeachingSchedule
from departments.models import ClassGroup, Department, Major
from scores.models import AttendanceRecord, Enrollment, Grade
from users.models import LoginLog, User
from users.permissions import IsSuperOrAcademicAdmin

from .models import OperationLog, RolePermission
from .serializers import OperationLogSerializer, RolePermissionSerializer
from .services import log_operation, to_json_text


class RolePermissionViewSet(viewsets.ModelViewSet):
    queryset = RolePermission.objects.all()
    serializer_class = RolePermissionSerializer
    permission_classes = [permissions.IsAuthenticated, IsSuperOrAcademicAdmin]

    def perform_create(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "role_permission", "create", entity.id, f"配置权限:{entity.role}-{entity.module_name}")

    def perform_update(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "role_permission", "update", entity.id, f"更新权限:{entity.role}-{entity.module_name}")


class OperationLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OperationLog.objects.select_related("operator")
    serializer_class = OperationLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsSuperOrAcademicAdmin]

    def get_queryset(self):
        queryset = super().get_queryset()
        module_name = self.request.query_params.get("module_name")
        action = self.request.query_params.get("action")

        if module_name:
            queryset = queryset.filter(module_name=module_name)
        if action:
            queryset = queryset.filter(action=action)
        return queryset


class DashboardOverviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        payload = {
            "department_count": Department.objects.count(),
            "major_count": Major.objects.count(),
            "class_count": ClassGroup.objects.count(),
            "course_count": Course.objects.count(),
            "teacher_count": User.objects.filter(role=User.ROLE_TEACHER).count(),
            "student_count": User.objects.filter(role=User.ROLE_STUDENT).count(),
            "enrollment_count": Enrollment.objects.count(),
            "grade_count": Grade.objects.count(),
            "pending_grade_count": Grade.objects.filter(audit_status=Grade.AUDIT_PENDING).count(),
            "login_fail_count": LoginLog.objects.filter(is_success=False).count(),
        }

        if user.role == User.ROLE_TEACHER:
            payload["my_schedule_count"] = TeachingSchedule.objects.filter(teacher=user).count()
            payload["my_grade_pending"] = Grade.objects.filter(
                course__schedules__teacher=user,
                audit_status=Grade.AUDIT_PENDING,
            ).distinct().count()
        elif user.role == User.ROLE_STUDENT:
            payload["my_enrollment_count"] = Enrollment.objects.filter(student=user).count()
            payload["my_grade_avg"] = (
                Grade.objects.filter(student=user).aggregate(value=Count("id"))
            ).get("value", 0)
        elif user.role == User.ROLE_COUNSELOR:
            payload["managed_class_count"] = ClassGroup.objects.filter(counselor=user).count()
            payload["managed_student_count"] = User.objects.filter(class_group__counselor=user, role=User.ROLE_STUDENT).count()

        return Response(payload)


class BackupView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsSuperOrAcademicAdmin]

    def get(self, request):
        payload = {
            "departments": list(Department.objects.values()),
            "majors": list(Major.objects.values()),
            "classes": list(ClassGroup.objects.values()),
            "users": list(
                User.objects.values(
                    "id",
                    "username",
                    "password",
                    "first_name",
                    "email",
                    "role",
                    "employee_or_student_id",
                    "department_id",
                    "major_id",
                    "class_group_id",
                    "phone",
                    "gender",
                    "birth_date",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "date_joined",
                    "last_login",
                )
            ),
            "courses": list(Course.objects.values()),
            "teacher_courses": list(TeacherCourseAssignment.objects.values()),
            "schedules": list(TeachingSchedule.objects.values()),
            "materials": list(CourseMaterial.objects.values()),
            "enrollments": list(Enrollment.objects.values()),
            "grades": list(Grade.objects.values()),
            "attendance": list(AttendanceRecord.objects.values()),
            "role_permissions": list(RolePermission.objects.values()),
        }

        log_operation(request.user, "system", "backup", "", "执行数据备份")
        response = HttpResponse(to_json_text(payload), content_type="application/json; charset=utf-8")
        response["Content-Disposition"] = "attachment; filename=jiaowu_backup.json"
        return response


class RestoreView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsSuperOrAcademicAdmin]

    def post(self, request):
        payload = request.data
        if "file" in request.FILES:
            payload = json.loads(request.FILES["file"].read().decode("utf-8"))
        elif not isinstance(payload, dict):
            return Response({"detail": "无效恢复数据"}, status=status.HTTP_400_BAD_REQUEST)

        required_keys = [
            "departments",
            "majors",
            "classes",
            "users",
            "courses",
            "teacher_courses",
            "schedules",
            "materials",
            "enrollments",
            "grades",
            "attendance",
            "role_permissions",
        ]
        missing = [key for key in required_keys if key not in payload]
        if missing:
            return Response({"detail": f"缺少字段: {','.join(missing)}"}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            AttendanceRecord.objects.all().delete()
            Grade.objects.all().delete()
            Enrollment.objects.all().delete()
            CourseMaterial.objects.all().delete()
            TeachingSchedule.objects.all().delete()
            TeacherCourseAssignment.objects.all().delete()
            Course.objects.all().delete()
            User.objects.exclude(username=request.user.username).delete()
            ClassGroup.objects.all().delete()
            Major.objects.all().delete()
            Department.objects.all().delete()
            RolePermission.objects.all().delete()

            Department.objects.bulk_create([Department(**row) for row in payload["departments"]])
            Major.objects.bulk_create([Major(**row) for row in payload["majors"]])
            ClassGroup.objects.bulk_create([ClassGroup(**row) for row in payload["classes"]])
            User.objects.bulk_create([User(**row) for row in payload["users"] if row.get("username") != request.user.username])
            Course.objects.bulk_create([Course(**row) for row in payload["courses"]])
            TeacherCourseAssignment.objects.bulk_create([TeacherCourseAssignment(**row) for row in payload["teacher_courses"]])
            TeachingSchedule.objects.bulk_create([TeachingSchedule(**row) for row in payload["schedules"]])
            CourseMaterial.objects.bulk_create([CourseMaterial(**row) for row in payload["materials"]])
            Enrollment.objects.bulk_create([Enrollment(**row) for row in payload["enrollments"]])
            Grade.objects.bulk_create([Grade(**row) for row in payload["grades"]])
            AttendanceRecord.objects.bulk_create([AttendanceRecord(**row) for row in payload["attendance"]])
            RolePermission.objects.bulk_create([RolePermission(**row) for row in payload["role_permissions"]])

        log_operation(request.user, "system", "restore", "", "执行数据恢复")
        return Response({"detail": "恢复完成"})
