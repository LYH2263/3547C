from django.core.management.base import BaseCommand

from courses.models import Course, TeacherCourseAssignment, TeachingSchedule
from departments.models import ClassGroup, Department, Major
from scores.models import Enrollment, Grade
from system_config.models import RolePermission
from users.models import User


class Command(BaseCommand):
    help = "Seed initial data for jiaowu system"

    def handle(self, *args, **options):
        admin = self._create_user(
            username="admin",
            password="Admin@123456",
            role=User.ROLE_SUPER_ADMIN,
            first_name="系统管理员",
            employee_or_student_id="A0001",
            is_staff=True,
            is_superuser=True,
        )
        academic_admin = self._create_user(
            username="jiaowu",
            password="Jiaowu@123456",
            role=User.ROLE_ACADEMIC_ADMIN,
            first_name="教务老师",
            employee_or_student_id="JW0001",
            is_staff=True,
        )

        cs_department, _ = Department.objects.get_or_create(
            name="计算机学院",
            defaults={
                "introduction": "聚焦软件工程、人工智能与数据科学方向。",
                "leader": academic_admin,
            },
        )
        ee_department, _ = Department.objects.get_or_create(
            name="电子信息学院",
            defaults={
                "introduction": "覆盖通信工程、电子科学与技术方向。",
                "leader": academic_admin,
            },
        )

        se_major, _ = Major.objects.get_or_create(
            code="SE001",
            defaults={
                "name": "软件工程",
                "department": cs_department,
                "schooling_years": 4,
            },
        )
        ai_major, _ = Major.objects.get_or_create(
            code="AI001",
            defaults={
                "name": "人工智能",
                "department": cs_department,
                "schooling_years": 4,
            },
        )

        counselor = self._create_user(
            username="counselor01",
            password="Counselor@123456",
            role=User.ROLE_COUNSELOR,
            first_name="辅导员一号",
            employee_or_student_id="FD0001",
            department=cs_department,
        )

        class_se, _ = ClassGroup.objects.get_or_create(
            major=se_major,
            name="软工2301",
            enrollment_year=2023,
            defaults={"counselor": counselor},
        )
        class_ai, _ = ClassGroup.objects.get_or_create(
            major=ai_major,
            name="智科2301",
            enrollment_year=2023,
            defaults={"counselor": counselor},
        )

        teacher = self._create_user(
            username="teacher01",
            password="Teacher@123456",
            role=User.ROLE_TEACHER,
            first_name="张老师",
            employee_or_student_id="T0001",
            department=cs_department,
        )
        teacher2 = self._create_user(
            username="teacher02",
            password="Teacher@123456",
            role=User.ROLE_TEACHER,
            first_name="李老师",
            employee_or_student_id="T0002",
            department=ee_department,
        )

        student = self._create_user(
            username="student01",
            password="Student@123456",
            role=User.ROLE_STUDENT,
            first_name="王同学",
            employee_or_student_id="S20230001",
            department=cs_department,
            major=se_major,
            class_group=class_se,
        )

        student2 = self._create_user(
            username="student02",
            password="Student@123456",
            role=User.ROLE_STUDENT,
            first_name="赵同学",
            employee_or_student_id="S20230002",
            department=cs_department,
            major=ai_major,
            class_group=class_ai,
        )

        c1, _ = Course.objects.get_or_create(
            code="CS101",
            defaults={
                "name": "Python程序设计",
                "department": cs_department,
                "credits": 3.0,
                "periods": 48,
                "course_type": Course.TYPE_REQUIRED,
                "semester": "2026-2027-1",
                "status": Course.STATUS_ENABLED,
            },
        )
        c2, _ = Course.objects.get_or_create(
            code="CS201",
            defaults={
                "name": "数据库原理",
                "department": cs_department,
                "credits": 4.0,
                "periods": 64,
                "course_type": Course.TYPE_REQUIRED,
                "semester": "2026-2027-1",
                "status": Course.STATUS_ENABLED,
            },
        )
        c3, _ = Course.objects.get_or_create(
            code="EE310",
            defaults={
                "name": "数字信号处理",
                "department": ee_department,
                "credits": 3.0,
                "periods": 48,
                "course_type": Course.TYPE_ELECTIVE,
                "semester": "2026-2027-1",
                "status": Course.STATUS_ENABLED,
            },
        )

        TeacherCourseAssignment.objects.get_or_create(teacher=teacher, course=c1, defaults={"created_by": admin})
        TeacherCourseAssignment.objects.get_or_create(teacher=teacher, course=c2, defaults={"created_by": admin})
        TeacherCourseAssignment.objects.get_or_create(teacher=teacher2, course=c3, defaults={"created_by": admin})

        TeachingSchedule.objects.get_or_create(
            course=c1,
            teacher=teacher,
            class_group=class_se,
            semester="2026-2027-1",
            weekday=1,
            section="1-2节",
            classroom="博学楼A201",
            week_range="1-16周",
        )
        TeachingSchedule.objects.get_or_create(
            course=c2,
            teacher=teacher,
            class_group=class_se,
            semester="2026-2027-1",
            weekday=3,
            section="3-4节",
            classroom="博学楼B305",
            week_range="1-16周",
        )
        TeachingSchedule.objects.get_or_create(
            course=c3,
            teacher=teacher2,
            class_group=class_ai,
            semester="2026-2027-1",
            weekday=4,
            section="5-6节",
            classroom="工学楼C102",
            week_range="1-16周",
        )

        e1, _ = Enrollment.objects.get_or_create(
            student=student,
            course=c1,
            semester="2026-2027-1",
            defaults={"status": Enrollment.STATUS_SELECTED},
        )
        Enrollment.objects.get_or_create(
            student=student,
            course=c2,
            semester="2026-2027-1",
            defaults={"status": Enrollment.STATUS_SELECTED},
        )
        Enrollment.objects.get_or_create(
            student=student2,
            course=c3,
            semester="2026-2027-1",
            defaults={"status": Enrollment.STATUS_SELECTED},
        )

        Grade.objects.get_or_create(
            enrollment=e1,
            defaults={
                "student": student,
                "course": c1,
                "semester": "2026-2027-1",
                "regular_score": 88,
                "final_score": 91,
                "grading_teacher": teacher,
                "audit_status": Grade.AUDIT_APPROVED,
                "audit_note": "初始成绩",
            },
        )

        module_names = [
            "department",
            "major",
            "class_group",
            "user",
            "course",
            "teacher_course",
            "schedule",
            "enrollment",
            "grade",
            "attendance",
            "role_permission",
            "system",
        ]

        default_rules = {
            User.ROLE_SUPER_ADMIN: dict(can_view=True, can_create=True, can_update=True, can_delete=True, can_export=True),
            User.ROLE_ACADEMIC_ADMIN: dict(can_view=True, can_create=True, can_update=True, can_delete=False, can_export=True),
            User.ROLE_TEACHER: dict(can_view=True, can_create=False, can_update=False, can_delete=False, can_export=True),
            User.ROLE_STUDENT: dict(can_view=True, can_create=False, can_update=False, can_delete=False, can_export=False),
            User.ROLE_COUNSELOR: dict(can_view=True, can_create=False, can_update=True, can_delete=False, can_export=True),
        }

        for role, perm in default_rules.items():
            for module_name in module_names:
                RolePermission.objects.update_or_create(
                    role=role,
                    module_name=module_name,
                    defaults=perm,
                )

        self.stdout.write(self.style.SUCCESS("Seed data completed."))

    def _create_user(
        self,
        username,
        password,
        role,
        first_name,
        employee_or_student_id,
        department=None,
        major=None,
        class_group=None,
        is_staff=False,
        is_superuser=False,
    ):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "first_name": first_name,
                "role": role,
                "employee_or_student_id": employee_or_student_id,
                "department": department,
                "major": major,
                "class_group": class_group,
                "is_staff": is_staff,
                "is_superuser": is_superuser,
                "is_active": True,
            },
        )
        if created:
            user.set_password(password)
            user.save()
        else:
            changed = False
            for key, value in {
                "first_name": first_name,
                "role": role,
                "employee_or_student_id": employee_or_student_id,
                "department": department,
                "major": major,
                "class_group": class_group,
                "is_staff": is_staff,
                "is_superuser": is_superuser,
            }.items():
                if getattr(user, key) != value:
                    setattr(user, key, value)
                    changed = True
            if changed:
                user.save()
            if not user.check_password(password):
                user.set_password(password)
                user.save(update_fields=["password"])

        return user
