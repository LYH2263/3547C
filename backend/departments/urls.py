from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ClassGroupViewSet, DepartmentViewSet, MajorViewSet

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
router.register("majors", MajorViewSet, basename="major")
router.register("classes", ClassGroupViewSet, basename="class-group")

urlpatterns = [
    path("", include(router.urls)),
]
