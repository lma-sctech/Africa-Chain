from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from apps.accounts.models import AccountProfile

User = get_user_model()


class CsrfTokenSerializer(serializers.Serializer):
    csrfToken = serializers.CharField()


class RegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    preferred_language = serializers.ChoiceField(
        choices=AccountProfile.Language.choices,
        default=AccountProfile.Language.FR,
    )

    def validate_username(self, value: str) -> str:
        value = value.strip()
        if not value or User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Ce nom d’utilisateur est indisponible.")
        return value

    def validate_email(self, value: str) -> str:
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return value

    def validate_password(self, value: str) -> str:
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages)) from exc
        return value


class AccountProfileSerializer(serializers.Serializer):
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    email_verified = serializers.BooleanField(read_only=True)
    preferred_language = serializers.ChoiceField(
        choices=AccountProfile.Language.choices,
    )

    def update(self, instance, validated_data):
        language = validated_data.get("preferred_language")
        if language:
            instance.account_profile.preferred_language = language
            instance.account_profile.save(update_fields=["preferred_language", "updated_at"])
        return instance

    def to_representation(self, instance):
        profile = instance.account_profile
        return {
            "username": instance.get_username(),
            "email": instance.email,
            "email_verified": profile.email_verified,
            "preferred_language": profile.preferred_language,
        }


class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_password(self, value: str) -> str:
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages)) from exc
        return value


class EmailVerificationConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
