from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ChangePasswordView,
    LoginLogViewSet,
    LoginView,
    LogoutView,
    MeView,
    UserViewSet,
)

router = DefaultRouter()
router.register("accounts", UserViewSet, basename="account")
router.register("login-logs", LoginLogViewSet, basename="login-log")

urlpatterns = [
    path("auth/login/", LoginView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/me/", MeView.as_view()),
    path("auth/change-password/", ChangePasswordView.as_view()),
    path("", include(router.urls)),
]
