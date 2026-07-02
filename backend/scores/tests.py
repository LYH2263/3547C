from rest_framework import status
from rest_framework.test import APITestCase

from courses.models import Course, TeacherCourseAssignment, TeachingSchedule
from departments.models import ClassGroup, Department, Major
from scores.models import Enrollment, Grade
from users.models import User


class ScoreWorkflowTests(APITestCase):
    def setUp(self):
        self.department = Department.objects.create(name="测试院系")
        self.major = Major.objects.create(name="测试专业", code="TST01", department=self.department, schooling_years=4)

        self.counselor = User.objects.create_user(
            username="c1",
            password="Pass@123456",
            role=User.ROLE_COUNSELOR,
            first_name="辅导员",
            employee_or_student_id="FD001",
            department=self.department,
        )
        self.class_group = ClassGroup.objects.create(
            name="测试班",
            major=self.major,
            counselor=self.counselor,
            enrollment_year=2024,
        )

        self.teacher = User.objects.create_user(
            username="t1",
            password="Pass@123456",
            role=User.ROLE_TEACHER,
            first_name="教师",
            employee_or_student_id="T001",
            department=self.department,
        )
        self.student = User.objects.create_user(
            username="s1",
            password="Pass@123456",
            role=User.ROLE_STUDENT,
            first_name="学生",
            employee_or_student_id="S001",
            department=self.department,
            major=self.major,
            class_group=self.class_group,
        )
        self.admin = User.objects.create_user(
            username="a1",
            password="Pass@123456",
            role=User.ROLE_SUPER_ADMIN,
            first_name="管理员",
            employee_or_student_id="A001",
            is_staff=True,
            is_superuser=True,
        )

        self.course = Course.objects.create(
            name="测试课程",
            code="COURSE001",
            department=self.department,
            credits=3.0,
            periods=48,
            course_type=Course.TYPE_REQUIRED,
            semester="2026-2027-1",
            status=Course.STATUS_ENABLED,
        )
        TeacherCourseAssignment.objects.create(teacher=self.teacher, course=self.course, created_by=self.admin)
        TeachingSchedule.objects.create(
            course=self.course,
            teacher=self.teacher,
            class_group=self.class_group,
            semester="2026-2027-1",
            weekday=2,
            section="1-2节",
            classroom="A101",
            week_range="1-16周",
        )

    def _login(self, username, password):
        response = self.client.post(
            "/api/users/auth/login/",
            {"username": username, "password": password},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_student_enroll_success(self):
        self._login("s1", "Pass@123456")
        response = self.client.post(
            "/api/enrollments/",
            {
                "course": self.course.id,
                "semester": "2026-2027-1",
                "status": Enrollment.STATUS_SELECTED,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(Enrollment.objects.filter(student=self.student, course=self.course).count(), 1)

    def test_teacher_can_input_grade_for_assigned_course(self):
        enrollment = Enrollment.objects.create(
            student=self.student,
            course=self.course,
            semester="2026-2027-1",
            status=Enrollment.STATUS_SELECTED,
        )
        self._login("t1", "Pass@123456")
        response = self.client.post(
            "/api/grades/",
            {
                "enrollment": enrollment.id,
                "student": self.student.id,
                "course": self.course.id,
                "semester": "2026-2027-1",
                "regular_score": "88.00",
                "final_score": "92.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Grade.objects.count(), 1)

    def test_admin_can_audit_grade(self):
        enrollment = Enrollment.objects.create(
            student=self.student,
            course=self.course,
            semester="2026-2027-1",
            status=Enrollment.STATUS_SELECTED,
        )
        grade = Grade.objects.create(
            enrollment=enrollment,
            student=self.student,
            course=self.course,
            semester="2026-2027-1",
            regular_score=80,
            final_score=80,
            grading_teacher=self.teacher,
        )

        self._login("a1", "Pass@123456")
        response = self.client.post(
            f"/api/grades/{grade.id}/audit/",
            {"audit_status": Grade.AUDIT_APPROVED, "audit_note": "通过"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        grade.refresh_from_db()
        self.assertEqual(grade.audit_status, Grade.AUDIT_APPROVED)
