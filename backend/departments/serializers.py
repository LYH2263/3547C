from rest_framework import serializers

from .models import ClassGroup, Department, Major


class DepartmentSerializer(serializers.ModelSerializer):
    leader_name = serializers.CharField(source="leader.first_name", read_only=True)

    class Meta:
        model = Department
        fields = ["id", "name", "introduction", "created_at", "leader", "leader_name"]


class MajorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Major
        fields = ["id", "name", "department", "department_name", "code", "schooling_years"]


class ClassGroupSerializer(serializers.ModelSerializer):
    major_name = serializers.CharField(source="major.name", read_only=True)
    department_name = serializers.CharField(source="major.department.name", read_only=True)
    counselor_name = serializers.CharField(source="counselor.first_name", read_only=True)

    class Meta:
        model = ClassGroup
        fields = [
            "id",
            "name",
            "major",
            "major_name",
            "department_name",
            "counselor",
            "counselor_name",
            "enrollment_year",
        ]
