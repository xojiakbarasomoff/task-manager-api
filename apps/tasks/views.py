from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import TaskFilter
from .models import Category, Task
from .permissions import CategoryPermission, TaskPermission
from .serializers import (
    CategorySerializer,
    TaskDetailSerializer,
    TaskListSerializer,
    TaskWriteSerializer,
)


@extend_schema(tags=["categories"])
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = (CategoryPermission,)
    search_fields = ("name",)
    ordering_fields = ("name", "created_at")


@extend_schema_view(
    list=extend_schema(tags=["tasks"], description="Vazifalar ro'yxati (filtrlanadi)."),
    retrieve=extend_schema(tags=["tasks"]),
    create=extend_schema(tags=["tasks"]),
    update=extend_schema(tags=["tasks"]),
    partial_update=extend_schema(tags=["tasks"]),
    destroy=extend_schema(tags=["tasks"]),
)
class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.select_related("owner", "assignee", "category").all()
    permission_classes = (TaskPermission,)
    filterset_class = TaskFilter
    search_fields = ("title", "description")
    ordering_fields = ("created_at", "due_date", "priority", "status")

    def get_serializer_class(self):
        if self.action == "list":
            return TaskListSerializer
        if self.action in ("create", "update", "partial_update"):
            return TaskWriteSerializer
        return TaskDetailSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        # Manager va admin barchasini ko'radi, oddiy user faqat o'ziga tegishli
        if user.is_manager:
            return qs
        return qs.filter(owner=user) | qs.filter(assignee=user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(tags=["tasks"], description="Mening tasklarim (owner yoki assignee).")
    @action(detail=False, methods=["get"], url_path="my")
    def my(self, request):
        qs = self.get_queryset().filter(
            assignee=request.user
        ) | self.get_queryset().filter(owner=request.user)
        qs = qs.distinct()
        page = self.paginate_queryset(qs)
        serializer = TaskListSerializer(page or qs, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)
