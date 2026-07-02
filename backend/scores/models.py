from decimal import Decimal, ROUND_HALF_UP

from django.db import models


class Enrollment(models.Model):
    STATUS_SELECTED = "selected"
    STATUS_DROPPED = "dropped"
    STATUS_PENDING = "pending"
    STATUS_CHOICES = (
        (STATUS_SELECTED, "已选"),
        (STATUS_DROPPED, "退选"),
        (STATUS_PENDING, "审核中"),
    )

    student = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="enrollments")
    semester = models.CharField(max_length=32)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    selected_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-selected_at"]
        unique_together = ("student", "course", "semester")
        indexes = [
            models.Index(fields=["student", "semester"]),
            models.Index(fields=["status"]),
        ]


class Grade(models.Model):
    AUDIT_PENDING = "pending"
    AUDIT_APPROVED = "approved"
    AUDIT_REJECTED = "rejected"
    AUDIT_CHOICES = (
        (AUDIT_PENDING, "待审核"),
        (AUDIT_APPROVED, "已审核"),
        (AUDIT_REJECTED, "驳回"),
    )

    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name="grade")
    student = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="grades")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="grades")
    semester = models.CharField(max_length=32)
    regular_score = models.DecimalField(max_digits=5, decimal_places=2)
    final_score = models.DecimalField(max_digits=5, decimal_places=2)
    total_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    grading_teacher = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        related_name="graded_scores",
        null=True,
        blank=True,
    )
    audit_status = models.CharField(max_length=16, choices=AUDIT_CHOICES, default=AUDIT_PENDING)
    audit_note = models.CharField(max_length=255, blank=True, default="")
    recorded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        unique_together = ("student", "course", "semester")
        indexes = [models.Index(fields=["student", "semester"]), models.Index(fields=["audit_status"])]

    def save(self, *args, **kwargs):
        regular = Decimal(self.regular_score or 0)
        final = Decimal(self.final_score or 0)
        total = regular * Decimal("0.4") + final * Decimal("0.6")
        self.total_score = total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        super().save(*args, **kwargs)


class GradeChangeLog(models.Model):
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE, related_name="change_logs")
    modified_by = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, blank=True)
    before_regular = models.DecimalField(max_digits=5, decimal_places=2)
    before_final = models.DecimalField(max_digits=5, decimal_places=2)
    before_total = models.DecimalField(max_digits=5, decimal_places=2)
    after_regular = models.DecimalField(max_digits=5, decimal_places=2)
    after_final = models.DecimalField(max_digits=5, decimal_places=2)
    after_total = models.DecimalField(max_digits=5, decimal_places=2)
    reason = models.CharField(max_length=255, blank=True, default="")
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]


class AttendanceRecord(models.Model):
    STATUS_PRESENT = "present"
    STATUS_LATE = "late"
    STATUS_ABSENT = "absent"
    STATUS_LEAVE = "leave"
    STATUS_CHOICES = (
        (STATUS_PRESENT, "出勤"),
        (STATUS_LATE, "迟到"),
        (STATUS_ABSENT, "缺勤"),
        (STATUS_LEAVE, "请假"),
    )

    schedule = models.ForeignKey("courses.TeachingSchedule", on_delete=models.CASCADE, related_name="attendance_records")
    student = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="attendance_records")
    attendance_date = models.DateField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PRESENT)
    recorded_by = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        related_name="attendance_recorded",
        null=True,
        blank=True,
    )
    remark = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-attendance_date", "-id"]
        unique_together = ("schedule", "student", "attendance_date")
        indexes = [models.Index(fields=["student", "attendance_date"])]
