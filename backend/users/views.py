import logging
from datetime import timedelta

from django.contrib.auth import authenticate
from django.db.models import Q
from django.utils import timezone
from rest_framework import decorators, permissions, status, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from system_config.services import log_operation
from system_config.utils import build_csv_response

from .models import LoginLog, User
from .permissions import IsSuperOrAcademicAdmin
from .serializers import (
    ChangePasswordSerializer,
    LoginLogSerializer,
    LoginSerializer,
    MeUpdateSerializer,
    UserSerializer,
    UserWriteSerializer,
)

logger = logging.getLogger(__name__)


def _client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]
        remember_me = serializer.validated_data.get("remember_me", False)

        user = authenticate(username=username, password=password)
        LoginLog.objects.create(
            user=user,
            username=username,
            ip_address=_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
            is_success=bool(user),
        )

        if not user:
            raise ValidationError("用户名或密码错误")

        if not user.is_active:
            raise ValidationError("账号已停用")

        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        if remember_me:
            refresh.set_exp(lifetime=timedelta(days=30))
            access.set_exp(lifetime=timedelta(days=7))

        payload = {
            "refresh": str(refresh),
            "access": str(access),
            "remember_me": remember_me,
            "user": UserSerializer(user).data,
        }
        log_operation(user, "auth", "login", user.id, f"登录成功:{timezone.now().isoformat()}")
        return Response(payload)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh = request.data.get("refresh", "")
        if refresh:
            try:
                token = RefreshToken(refresh)
                token.blacklist()
            except Exception as exc:
                logger.warning("token blacklist failed: %s", exc)

        log_operation(request.user, "auth", "logout", request.user.id, "用户退出登录")
        return Response({"detail": "退出成功"})


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = MeUpdateSerializer(instance=request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_operation(request.user, "profile", "update", request.user.id, "更新个人资料")
        return Response(UserSerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        old_password = serializer.validated_data["old_password"]
        new_password = serializer.validated_data["new_password"]

        if not request.user.check_password(old_password):
            raise ValidationError("原密码错误")

        request.user.set_password(new_password)
        request.user.save(update_fields=["password"])
        log_operation(request.user, "profile", "change_password", request.user.id, "修改密码")
        return Response({"detail": "密码修改成功"})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("department", "major", "class_group")
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update", "bulk_upsert"]:
            return UserWriteSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy", "bulk_upsert"]:
            return [permissions.IsAuthenticated(), IsSuperOrAcademicAdmin()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        role = self.request.query_params.get("role")
        department_id = self.request.query_params.get("department")
        major_id = self.request.query_params.get("major")
        class_group_id = self.request.query_params.get("class_group")
        keyword = self.request.query_params.get("keyword", "").strip()

        if role:
            queryset = queryset.filter(role=role)
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        if major_id:
            queryset = queryset.filter(major_id=major_id)
        if class_group_id:
            queryset = queryset.filter(class_group_id=class_group_id)
        if keyword:
            queryset = queryset.filter(
                Q(username__icontains=keyword)
                | Q(first_name__icontains=keyword)
                | Q(employee_or_student_id__icontains=keyword)
            )

        if user.role == User.ROLE_COUNSELOR:
            queryset = queryset.filter(class_group__counselor=user, role=User.ROLE_STUDENT)
        elif user.role == User.ROLE_TEACHER:
            queryset = queryset.filter(id=user.id)
        elif user.role == User.ROLE_STUDENT:
            queryset = queryset.filter(id=user.id)

        return queryset

    def perform_create(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "user", "create", entity.id, f"创建用户:{entity.username}")

    def perform_update(self, serializer):
        entity = serializer.save()
        log_operation(self.request.user, "user", "update", entity.id, f"更新用户:{entity.username}")

    def perform_destroy(self, instance):
        entity_id = instance.id
        username = instance.username
        instance.delete()
        log_operation(self.request.user, "user", "delete", entity_id, f"删除用户:{username}")

    @decorators.action(detail=False, methods=["post"])
    def bulk_upsert(self, request):
        records = request.data.get("records", [])
        if not isinstance(records, list) or not records:
            return Response({"detail": "records 不能为空"}, status=status.HTTP_400_BAD_REQUEST)

        created = 0
        updated = 0

        for item in records:
            username = str(item.get("username", "")).strip()
            if not username:
                continue
            defaults = {
                "first_name": str(item.get("first_name", "")).strip(),
                "email": str(item.get("email", "")).strip(),
                "role": item.get("role", User.ROLE_STUDENT),
                "employee_or_student_id": item.get("employee_or_student_id") or None,
                "department_id": item.get("department") or None,
                "major_id": item.get("major") or None,
                "class_group_id": item.get("class_group") or None,
                "phone": str(item.get("phone", "")).strip(),
                "gender": item.get("gender", User.GENDER_UNKNOWN),
                "is_active": bool(item.get("is_active", True)),
            }
            user, is_created = User.objects.get_or_create(username=username, defaults=defaults)
            if is_created:
                raw_password = str(item.get("password", "ChangeMe123"))
                user.set_password(raw_password)
                user.save(update_fields=["password"])
                created += 1
            else:
                for key, value in defaults.items():
                    setattr(user, key, value)
                if item.get("password"):
                    user.set_password(str(item.get("password")))
                user.save()
                updated += 1

        log_operation(request.user, "user", "bulk_upsert", "", f"created={created},updated={updated}")
        return Response({"created": created, "updated": updated})

    @decorators.action(detail=False, methods=["get"])
    def export_csv(self, request):
        rows = [
            [
                str(item.id),
                item.username,
                item.first_name,
                item.get_role_display(),
                item.employee_or_student_id or "",
                item.department.name if item.department else "",
                item.major.name if item.major else "",
                item.class_group.name if item.class_group else "",
                item.phone,
                item.get_gender_display(),
                "是" if item.is_active else "否",
            ]
            for item in self.get_queryset()
        ]
        return build_csv_response(
            "users.csv",
            ["ID", "用户名", "姓名", "角色", "学号/工号", "院系", "专业", "班级", "联系电话", "性别", "启用"],
            rows,
        )


class LoginLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LoginLog.objects.select_related("user")
    serializer_class = LoginLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsSuperOrAcademicAdmin]

    def get_queryset(self):
        queryset = super().get_queryset()
        username = self.request.query_params.get("username", "").strip()
        is_success = self.request.query_params.get("is_success")

        if username:
            queryset = queryset.filter(username__icontains=username)
        if is_success in ["true", "false"]:
            queryset = queryset.filter(is_success=(is_success == "true"))

        return queryset
