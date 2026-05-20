from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .permissions import IsAdmin
from .serializers import (
    ChangeRoleSerializer,
    CustomTokenObtainPairSerializer,
    RegisterSerializer,
    UserSerializer,
)

User = get_user_model()


@extend_schema(tags=["auth"])
class RegisterView(generics.CreateAPIView):
    """POST /api/v1/auth/register/ — yangi user yaratish."""

    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = RegisterSerializer


@extend_schema(tags=["auth"])
class LoginView(TokenObtainPairView):
    """POST /api/v1/auth/login/ — JWT access + refresh oladi."""

    serializer_class = CustomTokenObtainPairSerializer


@extend_schema(tags=["auth"], responses=UserSerializer)
class MeView(APIView):
    """GET /api/v1/auth/me/ — joriy foydalanuvchi ma'lumotlari."""

    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UserSerializer

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


@extend_schema(tags=["users"])
class UserListView(generics.ListAPIView):
    """GET /api/v1/auth/users/ — faqat admin ko'ra oladi."""

    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = UserSerializer
    permission_classes = (IsAdmin,)


@extend_schema(tags=["users"], request=ChangeRoleSerializer, responses=UserSerializer)
class ChangeRoleView(APIView):
    """PATCH /api/v1/auth/users/<id>/role/ — adminning role o'zgartirishi."""

    permission_classes = (IsAdmin,)
    serializer_class = ChangeRoleSerializer

    def patch(self, request, user_id: int):
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response(
                {"detail": "Foydalanuvchi topilmadi."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ChangeRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user.role = serializer.validated_data["role"]
        user.save(update_fields=["role"])
        return Response(UserSerializer(user).data)
