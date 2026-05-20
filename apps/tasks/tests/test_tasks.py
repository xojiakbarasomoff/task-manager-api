"""Tasks endpointlari uchun testlar."""
import pytest
from django.urls import reverse

from apps.tasks.models import Task


@pytest.mark.django_db
class TestTaskCreate:
    url = reverse("task-list")

    def test_user_cannot_create_task(self, auth_client, category):
        response = auth_client.post(
            self.url,
            {"title": "New task", "category": category.id},
        )
        assert response.status_code == 403

    def test_manager_can_create_task(self, manager_client, category, user):
        response = manager_client.post(
            self.url,
            {
                "title": "Yangi task",
                "description": "test",
                "category": category.id,
                "assignee": user.id,
                "priority": "HIGH",
            },
        )
        assert response.status_code == 201
        assert Task.objects.filter(title="Yangi task").exists()

    def test_admin_can_create_task(self, admin_client, category):
        response = admin_client.post(
            self.url,
            {"title": "Admin task", "category": category.id},
        )
        assert response.status_code == 201

    def test_title_validation(self, manager_client):
        response = manager_client.post(self.url, {"title": "ab"})
        assert response.status_code == 400


@pytest.mark.django_db
class TestTaskRead:
    def test_user_sees_only_assigned_tasks(self, auth_client, user, manager, category):
        own = Task.objects.create(title="Mine", owner=user, assignee=user, category=category)
        Task.objects.create(title="Other", owner=manager, assignee=manager, category=category)

        response = auth_client.get(reverse("task-list"))
        assert response.status_code == 200
        ids = [t["id"] for t in response.data["results"]]
        assert own.id in ids
        assert len(ids) == 1

    def test_manager_sees_all_tasks(self, manager_client, user, manager, category):
        Task.objects.create(title="A", owner=user, assignee=user, category=category)
        Task.objects.create(title="B", owner=manager, assignee=manager, category=category)

        response = manager_client.get(reverse("task-list"))
        assert response.status_code == 200
        assert response.data["count"] == 2

    def test_my_endpoint(self, auth_client, user, manager, category):
        Task.objects.create(title="Mine", owner=user, assignee=user, category=category)
        Task.objects.create(title="NotMine", owner=manager, assignee=manager, category=category)

        response = auth_client.get(reverse("task-my"))
        assert response.status_code == 200
        titles = [t["title"] for t in response.data["results"]]
        assert "Mine" in titles
        assert "NotMine" not in titles


@pytest.mark.django_db
class TestTaskUpdate:
    def test_owner_can_update_task(self, manager_client, manager, category):
        t = Task.objects.create(title="Old", owner=manager, category=category)
        url = reverse("task-detail", args=[t.id])
        response = manager_client.patch(url, {"title": "Updated"})
        assert response.status_code == 200
        t.refresh_from_db()
        assert t.title == "Updated"

    def test_assignee_can_only_change_status(self, auth_client, user, manager, category):
        t = Task.objects.create(
            title="Task", owner=manager, assignee=user, category=category
        )
        url = reverse("task-detail", args=[t.id])

        # Statusni o'zgartirish — ruxsat
        r1 = auth_client.patch(url, {"status": "DONE"})
        assert r1.status_code == 200

        # Title o'zgartirishga harakat — ruxsat yo'q
        r2 = auth_client.patch(url, {"title": "Hacked"})
        assert r2.status_code == 403

    def test_random_user_cannot_update(self, api_client, user, manager, category):
        from django.contrib.auth import get_user_model
        other = get_user_model().objects.create_user(
            email="other@example.com", password="StrongPass123!"
        )
        t = Task.objects.create(title="Task", owner=manager, assignee=user, category=category)
        api_client.force_authenticate(user=other)
        url = reverse("task-detail", args=[t.id])
        response = api_client.patch(url, {"status": "DONE"})
        # other ko'rmaydiyam queryset'da, demak 404
        assert response.status_code in (403, 404)


@pytest.mark.django_db
class TestTaskFilters:
    def test_filter_by_status(self, manager_client, manager, category):
        Task.objects.create(title="A", owner=manager, status="TODO", category=category)
        Task.objects.create(title="B", owner=manager, status="DONE", category=category)

        response = manager_client.get(reverse("task-list") + "?status=DONE")
        assert response.status_code == 200
        assert response.data["count"] == 1
        assert response.data["results"][0]["status"] == "DONE"

    def test_search(self, manager_client, manager, category):
        Task.objects.create(title="Django learning", owner=manager, category=category)
        Task.objects.create(title="React app", owner=manager, category=category)

        response = manager_client.get(reverse("task-list") + "?search=Django")
        assert response.status_code == 200
        assert response.data["count"] == 1


@pytest.mark.django_db
class TestCategoryEndpoints:
    url = reverse("category-list")

    def test_anyone_authenticated_can_list(self, auth_client, category):
        response = auth_client.get(self.url)
        assert response.status_code == 200
        assert response.data["count"] >= 1

    def test_user_cannot_create_category(self, auth_client):
        response = auth_client.post(self.url, {"name": "Frontend"})
        assert response.status_code == 403

    def test_manager_can_create_category(self, manager_client):
        response = manager_client.post(self.url, {"name": "Frontend"})
        assert response.status_code == 201
