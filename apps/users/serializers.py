from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.hashers import check_password

from .models import User, Role

password_validator = RegexValidator(
    regex=r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$',
    message="Password must contain at least 8 characters, one uppercase, one lowercase, one number, and one special character."
)

email_validator = RegexValidator(
    regex=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
    message="Enter a valid email address."
    )

class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        validators=[email_validator]
    )

    password = serializers.CharField(
        write_only=True,
        validators=[password_validator]
    )

    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["email", "full_name", "password", "confirm_password"]

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        return User.objects.create_user(**validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["full_name"] = user.full_name
        return token

    def validate(self, attrs):
        email = attrs.get("email", "").lower()
        password = attrs.get("password")

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({
                "email": "No account found with this email."
            })

        if not check_password(password, user.password):
            raise serializers.ValidationError({
                "password": "Incorrect password."
            })

        if not user.is_active:
            raise serializers.ValidationError({
                "detail": "This account has been deactivated. Please contact admin."
            })

        refresh = self.get_token(user)

        data = {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user_role": user.role
        }

        return data


class UserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "full_name", "role", "is_active", "date_joined", "last_login"]
        read_only_fields = ["id", "email", "role", "is_active", "date_joined", "last_login"]


class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "full_name", "role", "is_active", "date_joined"]
        read_only_fields = fields


class AdminUserCreateSerializer(serializers.ModelSerializer):
    """Used by admins to create users and assign roles."""
    email = serializers.EmailField(
        validators=[email_validator]
    )

    password = serializers.CharField(
        write_only=True,
        validators=[password_validator]
    )

    password = serializers.CharField(
        write_only=True,
        validators=[password_validator]
    )

    role = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ["email", "full_name", "role", "password"]

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )
        return value

    def validate_role(self, value):
        if value not in Role.values:
            raise serializers.ValidationError(f"Invalid role. Choose from: {', '.join(Role.values)}")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class AdminUserUpdateSerializer(serializers.ModelSerializer):
    """Used by admins to update role or status of any user."""

    class Meta:
        model = User
        fields = ["full_name", "role", "is_active"]

    def validate_role(self, value):
        if value not in Role.values:
            raise serializers.ValidationError(f"Invalid role. Choose from: {', '.join(Role.values)}")
        return value

    def validate(self, attrs):
        request = self.context["request"]
        target_user = self.instance
        # Prevent admin from demoting themselves
        if target_user == request.user and "role" in attrs and attrs["role"] != Role.ADMIN:
            raise serializers.ValidationError({"role": "You cannot change your own role."})
        # Prevent admin from deactivating themselves
        if target_user == request.user and attrs.get("is_active") is False:
            raise serializers.ValidationError({"is_active": "You cannot deactivate your own account."})
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(
        write_only=True,
        validators=[password_validator]
    )
    confirm_new_password = serializers.CharField(write_only=True)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_new_password"]:
            raise serializers.ValidationError({"confirm_new_password": "New passwords do not match."})
        return attrs

    def save(self):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        return user