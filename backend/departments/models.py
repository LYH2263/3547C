from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)
    introduction = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    leader = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        related_name="led_departments",
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return self.name


class Major(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="majors")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=32, unique=True)
    schooling_years = models.PositiveSmallIntegerField(default=4)

    class Meta:
        ordering = ["id"]
        unique_together = ("department", "name")
        indexes = [models.Index(fields=["department", "name"])]

    def __str__(self) -> str:
        return f"{self.department.name}-{self.name}"


class ClassGroup(models.Model):
    major = models.ForeignKey(Major, on_delete=models.CASCADE, related_name="classes")
    name = models.CharField(max_length=120)
    counselor = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        related_name="managed_classes",
        null=True,
        blank=True,
    )
    enrollment_year = models.PositiveIntegerField()

    class Meta:
        ordering = ["id"]
        unique_together = ("major", "name", "enrollment_year")
        indexes = [models.Index(fields=["major", "enrollment_year"])]

    def __str__(self) -> str:
        return f"{self.name}({self.enrollment_year})"
