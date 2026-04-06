from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AdminUserDetailView,
    AdminUserListCreateView,
    ChangePasswordView,
    LoginView,
    LogoutView,
    MeView,
    RegisterView,
)

urlpatterns = [
    # Auth
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("refresh-token/", TokenRefreshView.as_view(), name="token-refresh"),

    # Self-service
    path("me/", MeView.as_view(), name="me"),
    path("me/change-password/", ChangePasswordView.as_view(), name="change-password"),

    # Admin
    path("users/", AdminUserListCreateView.as_view(), name="admin-user-list-create"),
    path("users/<int:id>/", AdminUserDetailView.as_view(), name="admin-user-detail"),
]