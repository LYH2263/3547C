from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BackupView, DashboardOverviewView, OperationLogViewSet, RestoreView, RolePermissionViewSet

router = DefaultRouter()
router.register("permissions", RolePermissionViewSet, basename="role-permission")
router.register("operation-logs", OperationLogViewSet, basename="operation-log")

urlpatterns = [
    path("dashboard/overview/", DashboardOverviewView.as_view()),
    path("backup/", BackupView.as_view()),
    path("restore/", RestoreView.as_view()),
    path("", include(router.urls)),
]
