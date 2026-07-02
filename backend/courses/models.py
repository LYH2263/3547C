from django.db import models


class Course(models.Model):
    TYPE_REQUIRED = "required"
    TYPE_ELECTIVE = "elective"
    TYPE_CHOICES = (
        (TYPE_REQUIRED, "必修"),
        (TYPE_ELECTIVE, "选修"),
    )

    STATUS_ENABLED = "enabled"
    STATUS_DISABLED = "disabled"
    STATUS_CHOICES = (
        (STATUS_ENABLED, "启用"),
        (STATUS_DISABLED, "停用"),
    )

    name = models.CharField(max_length=120)
    code = models.CharField(max_length=32, unique=True)
    department = models.ForeignKey("departments.Department", on_delete=models.CASCADE, related_name="courses")
    credits = models.DecimalField(max_digits=4, decimal_places=1)
    periods = models.PositiveIntegerField(default=32)
    course_type = models.CharField(max_length=16, choices=TYPE_CHOICES, default=TYPE_REQUIRED)
    semester = models.CharField(max_length=32)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_ENABLED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["department", "semester"]),
            models.Index(fields=["status"]),
            models.Index(fields=["course_type"]),
        ]

    def __str__(self) -> str:
        return f"{self.name}({self.code})"


class TeacherCourseAssignment(models.Model):
    teacher = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="teaching_courses")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assigned_teachers")
    created_by = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        related_name="course_assignments_created",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("teacher", "course")
        indexes = [models.Index(fields=["teacher", "course"])]


class TeachingSchedule(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="schedules")
    teacher = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="schedules")
    class_group = models.ForeignKey("departments.ClassGroup", on_delete=models.CASCADE, related_name="schedules")
    semester = models.CharField(max_length=32)
    weekday = models.PositiveSmallIntegerField(help_text="1-7")
    section = models.CharField(max_length=32, help_text="如 1-2节")
    classroom = models.CharField(max_length=80)
    week_range = models.CharField(max_length=80, help_text="如 1-16周")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["teacher", "semester", "weekday", "section", "week_range"],
                name="uniq_teacher_schedule_slot",
            ),
            models.UniqueConstraint(
                fields=["classroom", "semester", "weekday", "section", "week_range"],
                name="uniq_classroom_schedule_slot",
            ),
        ]
        indexes = [
            models.Index(fields=["semester", "weekday"]),
            models.Index(fields=["teacher", "semester"]),
            models.Index(fields=["class_group", "semester"]),
        ]


class CourseMaterial(models.Model):
    schedule = models.ForeignKey(TeachingSchedule, on_delete=models.CASCADE, related_name="materials")
    teacher = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="course_materials")
    title = models.CharField(max_length=120)
    file_url = models.URLField(max_length=300)
    description = models.TextField(blank=True, default="")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]
        indexes = [models.Index(fields=["teacher", "uploaded_at"])]
