from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import LoginLog, User


class AuthTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="login_user",
            password="Pass@123456",
            role=User.ROLE_STUDENT,
            first_name="登录用户",
            employee_or_student_id="S10001",
        )

    def test_login_success_and_write_login_log(self):
        response = self.client.post(
            "/api/users/auth/login/",
            {"username": "login_user", "password": "Pass@123456", "remember_me": True},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertEqual(LoginLog.objects.filter(username="login_user", is_success=True).count(), 1)

    def test_login_fail_write_login_log(self):
        response = self.client.post(
            "/api/users/auth/login/",
            {"username": "login_user", "password": "wrong"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(LoginLog.objects.filter(username="login_user", is_success=False).count(), 1)
