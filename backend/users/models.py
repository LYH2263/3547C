from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_SUPER_ADMIN = "super_admin"
    ROLE_ACADEMIC_ADMIN = "academic_admin"
    ROLE_TEACHER = "teacher"
    ROLE_STUDENT = "student"
    ROLE_COUNSELOR = "counselor"

    ROLE_CHOICES = (
        (ROLE_SUPER_ADMIN, "超级管理员"),
        (ROLE_ACADEMIC_ADMIN, "教务管理员"),
        (ROLE_TEACHER, "教师"),
        (ROLE_STUDENT, "学生"),
        (ROLE_COUNSELOR, "辅导员"),
    )

    GENDER_UNKNOWN = "unknown"
    GENDER_MALE = "male"
    GENDER_FEMALE = "female"
    GENDER_CHOICES = (
        (GENDER_UNKNOWN, "未知"),
        (GENDER_MALE, "男"),
        (GENDER_FEMALE, "女"),
    )

    role = models.CharField(max_length=32, choices=ROLE_CHOICES, default=ROLE_STUDENT)
    employee_or_student_id = models.CharField(max_length=32, unique=True, null=True, blank=True)
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.SET_NULL,
        related_name="users",
        null=True,
        blank=True,
    )
    major = models.ForeignKey(
        "departments.Major",
        on_delete=models.SET_NULL,
        related_name="students",
        null=True,
        blank=True,
    )
    class_group = models.ForeignKey(
        "departments.ClassGroup",
        on_delete=models.SET_NULL,
        related_name="students",
        null=True,
        blank=True,
    )
    phone = models.CharField(max_length=20, blank=True, default="")
    gender = models.CharField(max_length=16, choices=GENDER_CHOICES, default=GENDER_UNKNOWN)
    birth_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["role"]),
            models.Index(fields=["employee_or_student_id"]),
            models.Index(fields=["department"]),
            models.Index(fields=["major"]),
            models.Index(fields=["class_group"]),
        ]


class LoginLog(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="login_logs",
        null=True,
        blank=True,
    )
    username = models.CharField(max_length=150)
    ip_address = models.CharField(max_length=64, blank=True, default="")
    user_agent = models.CharField(max_length=255, blank=True, default="")
    is_success = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["username"]),
            models.Index(fields=["is_success"]),
            models.Index(fields=["created_at"]),
        ]
