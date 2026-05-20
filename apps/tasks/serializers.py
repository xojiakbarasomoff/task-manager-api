from rest_framework import serializers

from apps.users.serializers import UserSerializer

from .models import Category, Task


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "description", "created_at")
        read_only_fields = ("id", "created_at")


class TaskListSerializer(serializers.ModelSerializer):
    """Ro'yxat uchun yengilroq serializer."""

    owner_email = serializers.EmailField(source="owner.email", read_only=True)
    assignee_email = serializers.EmailField(source="assignee.email", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "status",
            "priority",
            "due_date",
            "category_name",
            "owner_email",
            "assignee_email",
            "created_at",
        )


class TaskDetailSerializer(serializers.ModelSerializer):
    """Bitta vazifani to'liq ko'rish uchun."""

    owner = UserSerializer(read_only=True)
    assignee = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "status",
            "priority",
            "due_date",
            "category",
            "owner",
            "assignee",
            "created_at",
            "updated_at",
        )


class TaskWriteSerializer(serializers.ModelSerializer):
    """Yaratish va yangilash uchun."""

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "status",
            "priority",
            "due_date",
            "category",
            "assignee",
        )
        read_only_fields = ("id",)

    def validate_title(self, value: str) -> str:
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError(
                "Sarlavha kamida 3 ta belgidan iborat bo'lishi kerak."
            )
        return value
