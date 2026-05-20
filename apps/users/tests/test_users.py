"""Foydalanuvchi va auth endpointlari uchun testlar."""
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
class TestRegister:
    url = reverse("auth-register")

    def test_successful_registration(self, api_client):
        payload = {
            "email": "new@example.com",
            "full_name": "Yangi User",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = api_client.post(self.url, payload)
        assert response.status_code == 201
        assert User.objects.filter(email="new@example.com").exists()
        # Default role USER bo'lishi kerak
        assert User.objects.get(email="new@example.com").role == User.Role.USER

    def test_password_mismatch(self, api_client):
        payload = {
            "email": "x@example.com",
            "password": "StrongPass123!",
            "password2": "OtherPass123!",
        }
        response = api_client.post(self.url, payload)
        assert response.status_code == 400
        assert "password" in response.data

    def test_duplicate_email(self, api_client, user):
        payload = {
            "email": user.email,
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = api_client.post(self.url, payload)
        assert response.status_code == 400


@pytest.mark.django_db
class TestLogin:
    url = reverse("auth-login")

    def test_login_returns_tokens(self, api_client, user):
        response = api_client.post(
            self.url,
            {"email": user.email, "password": "StrongPass123!"},
        )
        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data
        assert response.data["user"]["email"] == user.email

    def test_login_invalid_credentials(self, api_client, user):
        response = api_client.post(
            self.url,
            {"email": user.email, "password": "wrong"},
        )
        assert response.status_code == 401


@pytest.mark.django_db
class TestMeEndpoint:
    url = reverse("auth-me")

    def test_authenticated_user_can_see_self(self, auth_client, user):
        response = auth_client.get(self.url)
        assert response.status_code == 200
        assert response.data["email"] == user.email

    def test_unauthenticated_user_cannot(self, api_client):
        response = api_client.get(self.url)
        assert response.status_code == 401


@pytest.mark.django_db
class TestAdminEndpoints:
    def test_user_list_requires_admin(self, auth_client):
        response = auth_client.get(reverse("users-list"))
        assert response.status_code == 403

    def test_admin_can_list_users(self, admin_client, user, manager):
        response = admin_client.get(reverse("users-list"))
        assert response.status_code == 200
        emails = [u["email"] for u in response.data["results"]]
        assert user.email in emails
        assert manager.email in emails

    def test_admin_can_change_role(self, admin_client, user):
        url = reverse("users-change-role", args=[user.id])
        response = admin_client.patch(url, {"role": "MANAGER"})
        assert response.status_code == 200
        user.refresh_from_db()
        assert user.role == User.Role.MANAGER

    def test_non_admin_cannot_change_role(self, auth_client, manager):
        url = reverse("users-change-role", args=[manager.id])
        response = auth_client.patch(url, {"role": "ADMIN"})
        assert response.status_code == 403
