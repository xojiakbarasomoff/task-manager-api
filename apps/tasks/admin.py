from django.contrib import admin

from .models import Category, Task


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "priority", "owner", "assignee", "due_date", "created_at")
    list_filter = ("status", "priority", "category")
    search_fields = ("title", "description", "owner__email", "assignee__email")
    raw_id_fields = ("owner", "assignee")
    date_hierarchy = "created_at"
