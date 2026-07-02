from rest_framework import decorators, permissions, status, viewsets
from rest_framework.response import Response

from system_config.services import log_operation
from system_config.utils import build_csv_response
from users.models import User
from users.permissions import IsSuperOrAcademicAdmin

from .models import ClassGroup, Department, Major
from .serializers import ClassGroupSerializer, DepartmentSerializer, MajorSerializer


class BaseDepartmentViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    module_name = "departments"

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy", "bulk_upsert"]:
            return [permissions.IsAuthenticated(), IsSuperOrAcademicAdmin()]
        return [permissions.IsAuthenticated()]

    def _search(self, queryset, fields):
        keyword = self.request.query_params.get("keyword", "").strip()
        if not keyword:
            return queryset

        condition = None
        from django.db.models import Q

        for field in fields:
            q = Q(**{f"{field}__icontains": keyword})
            condition = q if condition is None else (condition | q)
        return queryset.filter(condition) if condition else queryset


class DepartmentViewSet(BaseDepartmentViewSet):
    queryset = Department.objects.select_related("leader")
    serializer_class = DepartmentSerializer
    module_name = "department"

    def get_queryset(self):
        return self._search(super().get_queryset(), ["name", "introduction"]) 

    def perform_create(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, self.module_name, "create", entity.id, f"创建院系:{entity.name}")

    def perform_update(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, self.module_name, "update", entity.id, f"更新院系:{entity.name}")

    def perform_destroy(self, instance):
        name = instance.name
        entity_id = instance.id
        instance.delete()
        log_operation(self.request.user, self.module_name, "delete", entity_id, f"删除院系:{name}")

    @decorators.action(detail=False, methods=["post"])
    def bulk_upsert(self, request):
        records = request.data.get("records", [])
        if not isinstance(records, list) or not records:
            return Response({"detail": "records 不能为空"}, status=status.HTTP_400_BAD_REQUEST)

        created = 0
        updated = 0
        for item in records:
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            leader = None
            leader_id = item.get("leader")
            if leader_id:
                leader = User.objects.filter(id=leader_id).first()
            entity, is_created = Department.objects.update_or_create(
                name=name,
                defaults={
                    "introduction": str(item.get("introduction", "")).strip(),
                    "leader": leader,
                },
            )
            if is_created:
                created += 1
            else:
                updated += 1

        log_operation(request.user, self.module_name, "bulk_upsert", "", f"created={created},updated={updated}")
        return Response({"created": created, "updated": updated})

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.name,
                item.introduction,
                item.leader.first_name if item.leader else "",
                item.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "departments.csv",
            ["ID", "院系名称", "院系简介", "负责人", "创建时间"],
            rows,
        )


class MajorViewSet(BaseDepartmentViewSet):
    queryset = Major.objects.select_related("department")
    serializer_class = MajorSerializer
    module_name = "major"

    def get_queryset(self):
        queryset = super().get_queryset()
        department_id = self.request.query_params.get("department")
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        return self._search(queryset, ["name", "code", "department__name"])

    def perform_create(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, self.module_name, "create", entity.id, f"创建专业:{entity.name}")

    def perform_update(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, self.module_name, "update", entity.id, f"更新专业:{entity.name}")

    def perform_destroy(self, instance):
        name = instance.name
        entity_id = instance.id
        instance.delete()
        log_operation(self.request.user, self.module_name, "delete", entity_id, f"删除专业:{name}")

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
            department_id = item.get("department")
            department = Department.objects.filter(id=department_id).first()
            if not department:
                continue
            entity, is_created = Major.objects.update_or_create(
                code=code,
                defaults={
                    "name": str(item.get("name", "")).strip() or code,
                    "department": department,
                    "schooling_years": int(item.get("schooling_years", 4)),
                },
            )
            if is_created:
                created += 1
            else:
                updated += 1

        log_operation(request.user, self.module_name, "bulk_upsert", "", f"created={created},updated={updated}")
        return Response({"created": created, "updated": updated})

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [[str(item.id), item.name, item.department.name, item.code, str(item.schooling_years)] for item in self.get_queryset()]
        return build_csv_response(
            "majors.csv",
            ["ID", "专业名称", "所属院系", "专业代码", "学制"],
            rows,
        )


class ClassGroupViewSet(BaseDepartmentViewSet):
    queryset = ClassGroup.objects.select_related("major", "major__department", "counselor")
    serializer_class = ClassGroupSerializer
    module_name = "class_group"

    def get_queryset(self):
        queryset = super().get_queryset()
        major_id = self.request.query_params.get("major")
        enrollment_year = self.request.query_params.get("enrollment_year")
        if major_id:
            queryset = queryset.filter(major_id=major_id)
        if enrollment_year:
            queryset = queryset.filter(enrollment_year=enrollment_year)

        user = self.request.user
        if user.role == User.ROLE_COUNSELOR:
            queryset = queryset.filter(counselor=user)

        return self._search(queryset, ["name", "major__name", "major__department__name"])

    def perform_create(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, self.module_name, "create", entity.id, f"创建班级:{entity.name}")

    def perform_update(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, self.module_name, "update", entity.id, f"更新班级:{entity.name}")

    def perform_destroy(self, instance):
        name = instance.name
        entity_id = instance.id
        instance.delete()
        log_operation(self.request.user, self.module_name, "delete", entity_id, f"删除班级:{name}")

    @decorators.action(detail=False, methods=["post"])
    def bulk_upsert(self, request):
        records = request.data.get("records", [])
        if not isinstance(records, list) or not records:
            return Response({"detail": "records 不能为空"}, status=status.HTTP_400_BAD_REQUEST)

        created = 0
        updated = 0
        for item in records:
            major = Major.objects.filter(id=item.get("major")).first()
            if not major:
                continue
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            counselor = User.objects.filter(id=item.get("counselor"), role=User.ROLE_COUNSELOR).first()
            entity, is_created = ClassGroup.objects.update_or_create(
                major=major,
                name=name,
                enrollment_year=int(item.get("enrollment_year", 2024)),
                defaults={"counselor": counselor},
            )
            if is_created:
                created += 1
            else:
                updated += 1

        log_operation(request.user, self.module_name, "bulk_upsert", "", f"created={created},updated={updated}")
        return Response({"created": created, "updated": updated})

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.name,
                item.major.name,
                item.major.department.name,
                item.counselor.first_name if item.counselor else "",
                str(item.enrollment_year),
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "classes.csv",
            ["ID", "班级名称", "所属专业", "所属院系", "辅导员", "入学年份"],
            rows,
        )
