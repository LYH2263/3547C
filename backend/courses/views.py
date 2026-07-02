from django.db.models import Q
from rest_framework import decorators, permissions, status, viewsets
from rest_framework.response import Response

from departments.models import ClassGroup, Department
from system_config.services import log_operation
from system_config.utils import build_csv_response
from users.models import User
from users.permissions import IsSuperOrAcademicAdmin

from .models import Course, CourseMaterial, TeacherCourseAssignment, TeachingSchedule
from .serializers import (
    CourseMaterialSerializer,
    CourseSerializer,
    TeacherCourseAssignmentSerializer,
    TeachingScheduleSerializer,
)


class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer
    queryset = Course.objects.select_related("department")
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy", "bulk_upsert"]:
            return [permissions.IsAuthenticated(), IsSuperOrAcademicAdmin()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_value = self.request.query_params.get("status")
        semester = self.request.query_params.get("semester")
        department = self.request.query_params.get("department")
        keyword = self.request.query_params.get("keyword", "").strip()

        if status_value:
            queryset = queryset.filter(status=status_value)
        if semester:
            queryset = queryset.filter(semester=semester)
        if department:
            queryset = queryset.filter(department_id=department)
        if keyword:
            queryset = queryset.filter(Q(name__icontains=keyword) | Q(code__icontains=keyword))

        return queryset

    def perform_create(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "course", "create", entity.id, f"创建课程:{entity.name}")

    def perform_update(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "course", "update", entity.id, f"更新课程:{entity.name}")

    def perform_destroy(self, instance):
        entity_id = instance.id
        name = instance.name
        instance.delete()
        log_operation(self.request.user, "course", "delete", entity_id, f"删除课程:{name}")

    @decorators.action(detail=False, methods=["post"])
    def bulk_upsert(self, request):
        records = request.data.get("records", [])
        if not isinstance(records, list) or not records:
            return Response({"detail": "records 不能为空"}, status=status.HTTP_400_BAD_REQUEST)

        created = 0
        updated = 0
        for item in records:
            code = str(item.get("code", "")).strip()
            if not code:
                continue

            department = Department.objects.filter(id=item.get("department")).first()
            if not department:
                continue

            defaults = {
                "name": str(item.get("name", "")).strip() or code,
                "department": department,
                "credits": item.get("credits", 2.0),
                "periods": int(item.get("periods", 32)),
                "course_type": item.get("course_type", Course.TYPE_REQUIRED),
                "semester": str(item.get("semester", "2026-2027-1")),
                "status": item.get("status", Course.STATUS_ENABLED),
            }
            _, is_created = Course.objects.update_or_create(code=code, defaults=defaults)
            if is_created:
                created += 1
            else:
                updated += 1

        log_operation(request.user, "course", "bulk_upsert", "", f"created={created},updated={updated}")
        return Response({"created": created, "updated": updated})

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.name,
                item.code,
                item.department.name,
                str(item.credits),
                str(item.periods),
                item.get_course_type_display(),
                item.semester,
                item.get_status_display(),
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "courses.csv",
            ["ID", "课程名称", "课程代码", "所属院系", "学分", "课时", "课程类型", "开课学期", "状态"],
            rows,
        )


class TeacherCourseAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = TeacherCourseAssignmentSerializer
    queryset = TeacherCourseAssignment.objects.select_related("teacher", "course")
    permission_classes = [permissions.IsAuthenticated, IsSuperOrAcademicAdmin]

    def get_queryset(self):
        queryset = super().get_queryset()
        teacher_id = self.request.query_params.get("teacher")
        course_id = self.request.query_params.get("course")
        if teacher_id:
            queryset = queryset.filter(teacher_id=teacher_id)
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        return queryset

    def perform_create(self, serializer):
        entity = serializer.save(created_by=self.request.user)
        log_operation(self.request.user, "teacher_course", "create", entity.id, f"分配课程:{entity.course.name}")


class TeachingScheduleViewSet(viewsets.ModelViewSet):
    serializer_class = TeachingScheduleSerializer
    queryset = TeachingSchedule.objects.select_related("course", "teacher", "class_group", "class_group__major")
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAuthenticated(), IsSuperOrAcademicAdmin()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        semester = self.request.query_params.get("semester")
        week = self.request.query_params.get("week")
        class_id = self.request.query_params.get("class_group")
        if semester:
            queryset = queryset.filter(semester=semester)
        if week:
            queryset = queryset.filter(week_range__icontains=str(week))
        if class_id:
            queryset = queryset.filter(class_group_id=class_id)

        if user.role == User.ROLE_TEACHER:
            queryset = queryset.filter(teacher=user)
        elif user.role == User.ROLE_STUDENT and user.class_group_id:
            queryset = queryset.filter(class_group_id=user.class_group_id)
        elif user.role == User.ROLE_COUNSELOR:
            queryset = queryset.filter(class_group__counselor=user)

        return queryset

    def perform_create(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "schedule", "create", entity.id, f"创建排课:{entity.course.name}")

    def perform_update(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "schedule", "update", entity.id, f"更新排课:{entity.course.name}")

    def perform_destroy(self, instance):
        entity_id = instance.id
        course_name = instance.course.name
        instance.delete()
        log_operation(self.request.user, "schedule", "delete", entity_id, f"删除排课:{course_name}")

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.course.name,
                item.teacher.first_name,
                item.class_group.name,
                item.semester,
                str(item.weekday),
                item.section,
                item.classroom,
                item.week_range,
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "schedules.csv",
            ["ID", "课程", "教师", "班级", "学期", "星期", "节次", "地点", "周次"],
            rows,
        )


class CourseMaterialViewSet(viewsets.ModelViewSet):
    serializer_class = CourseMaterialSerializer
    queryset = CourseMaterial.objects.select_related("schedule", "teacher", "schedule__course")
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        schedule_id = self.request.query_params.get("schedule")
        if schedule_id:
            queryset = queryset.filter(schedule_id=schedule_id)

        if user.role == User.ROLE_TEACHER:
            queryset = queryset.filter(teacher=user)
        elif user.role == User.ROLE_STUDENT and user.class_group_id:
            queryset = queryset.filter(schedule__class_group_id=user.class_group_id)
        elif user.role == User.ROLE_COUNSELOR:
            queryset = queryset.filter(schedule__class_group__counselor=user)

        return queryset

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            if self.request.user.role in [User.ROLE_TEACHER, User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN]:
                return [permissions.IsAuthenticated()]
            return [permissions.IsAuthenticated(), IsSuperOrAcademicAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        user = self.request.user
        if user.role in [User.ROLE_SUPER_ADMIN, User.ROLE_ACADEMIC_ADMIN]:
            schedule = serializer.validated_data["schedule"]
            teacher = schedule.teacher
        else:
            teacher = user
        entity = serializer.save(teacher=teacher)
        log_operation(self.request.user, "course_material", "create", entity.id, f"上传资料:{entity.title}")
