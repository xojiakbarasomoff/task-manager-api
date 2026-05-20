from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    ChangeRoleView,
    LoginView,
    MeView,
    RegisterView,
    UserListView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("users/", UserListView.as_view(), name="users-list"),
    path("users/<int:user_id>/role/", ChangeRoleView.as_view(), name="users-change-role"),
]
