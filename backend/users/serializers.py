from django.contrib.auth import password_validation
from rest_framework import serializers

from .models import LoginLog, User


class UserSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    major_name = serializers.CharField(source="major.name", read_only=True)
    class_group_name = serializers.CharField(source="class_group.name", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "email",
            "role",
            "employee_or_student_id",
            "department",
            "department_name",
            "major",
            "major_name",
            "class_group",
            "class_group_name",
            "phone",
            "gender",
            "birth_date",
            "is_active",
            "date_joined",
        ]


class UserWriteSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "password",
            "first_name",
            "email",
            "role",
            "employee_or_student_id",
            "department",
            "major",
            "class_group",
            "phone",
            "gender",
            "birth_date",
            "is_active",
        ]

    def validate(self, attrs):
        role = attrs.get("role", getattr(self.instance, "role", None))
        class_group = attrs.get("class_group", getattr(self.instance, "class_group", None))
        major = attrs.get("major", getattr(self.instance, "major", None))

        if role == User.ROLE_STUDENT and not class_group:
            raise serializers.ValidationError("学生必须绑定班级")
        if role == User.ROLE_STUDENT and not major:
            raise serializers.ValidationError("学生必须绑定专业")
        if role in [User.ROLE_TEACHER, User.ROLE_COUNSELOR] and not attrs.get(
            "employee_or_student_id", getattr(self.instance, "employee_or_student_id", None)
        ):
            raise serializers.ValidationError("教师或辅导员必须填写工号")
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_password("ChangeMe123")
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)
    remember_me = serializers.BooleanField(default=False)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        password_validation.validate_password(value)
        return value


class MeUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "email", "phone", "gender", "birth_date"]


class LoginLogSerializer(serializers.ModelSerializer):
    user_display = serializers.CharField(source="user.first_name", read_only=True)

    class Meta:
        model = LoginLog
        fields = [
            "id",
            "user",
            "user_display",
            "username",
            "ip_address",
            "user_agent",
            "is_success",
            "created_at",
        ]
