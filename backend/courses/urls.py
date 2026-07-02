from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CourseMaterialViewSet, CourseViewSet, TeacherCourseAssignmentViewSet, TeachingScheduleViewSet

router = DefaultRouter()
router.register("courses", CourseViewSet, basename="course")
router.register("teacher-courses", TeacherCourseAssignmentViewSet, basename="teacher-course")
router.register("schedules", TeachingScheduleViewSet, basename="schedule")
router.register("materials", CourseMaterialViewSet, basename="material")

urlpatterns = [
    path("", include(router.urls)),
]
