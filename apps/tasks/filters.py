from django_filters import rest_framework as filters

from .models import Task


class TaskFilter(filters.FilterSet):
    """Tasklar uchun filtrlash: status, priority, category, assignee, sana oralig'i."""

    due_from = filters.DateFilter(field_name="due_date", lookup_expr="gte")
    due_to = filters.DateFilter(field_name="due_date", lookup_expr="lte")
    is_overdue = filters.BooleanFilter(method="filter_overdue")

    class Meta:
        model = Task
        fields = {
            "status": ["exact"],
            "priority": ["exact"],
            "category": ["exact"],
            "assignee": ["exact"],
            "owner": ["exact"],
        }

    def filter_overdue(self, queryset, name, value):
        from django.utils import timezone
        today = timezone.now().date()
        if value:
            return queryset.filter(due_date__lt=today).exclude(status=Task.Status.DONE)
        return queryset
