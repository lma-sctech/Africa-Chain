from rest_framework.permissions import BasePermission

from apps.accounts.models import AccountProfile


def is_personal_member(user) -> bool:
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_staff or user.is_superuser:
        return False
    try:
        user.account_profile
    except AccountProfile.DoesNotExist:
        return False
    return True


class PersonalMemberPermission(BasePermission):
    message = "Un compte membre est requis."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user.is_authenticated:
            return False
        if not user.is_active or user.is_staff or user.is_superuser:
            return False

        # Closed features return their documented 503 response without exposing data.
        from django.conf import settings

        if not (
            settings.PUBLIC_ACCOUNTS_ENABLED
            and settings.DIRECTORY_PUBLIC_LISTINGS_ENABLED
            and settings.DIRECTORY_CLAIMS_ENABLED
        ):
            return True
        return is_personal_member(user)


class VerifiedMemberPermission(PersonalMemberPermission):
    message = "Un compte membre actif avec une adresse e-mail vérifiée est requis."

    def has_permission(self, request, view) -> bool:
        if not super().has_permission(request, view):
            return False

        from django.conf import settings

        if not (
            settings.PUBLIC_ACCOUNTS_ENABLED
            and settings.DIRECTORY_PUBLIC_LISTINGS_ENABLED
            and settings.DIRECTORY_CLAIMS_ENABLED
        ):
            return True

        profile = request.user.account_profile
        email = request.user.email.strip().casefold()
        return profile.email_verified and email == profile.email_normalized.strip().casefold()
