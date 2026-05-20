"""Umumiy pytest fixturalari."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.tasks.models import Category, Task

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="user@example.com",
        password="StrongPass123!",
        full_name="Oddiy User",
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        email="manager@example.com",
        password="StrongPass123!",
        full_name="Manager User",
        role=User.Role.MANAGER,
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        email="admin@example.com",
        password="StrongPass123!",
        full_name="Admin User",
        role=User.Role.ADMIN,
    )


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def manager_client(api_client, manager):
    api_client.force_authenticate(user=manager)
    return api_client


@pytest.fixture
def admin_client(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client


@pytest.fixture
def category(db):
    return Category.objects.create(name="Backend", description="BE ishlari")


@pytest.fixture
def task(user, category):
    return Task.objects.create(
        title="Test task",
        description="Description",
        owner=user,
        assignee=user,
        category=category,
    )
