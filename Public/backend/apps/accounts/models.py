from __future__ import annotations

from django.conf import settings
from django.db import models


class AccountProfile(models.Model):
    class Language(models.TextChoices):
        FR = "fr", "Français"
        EN = "en", "English"
        AR = "ar", "العربية"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account_profile",
    )
    email_normalized = models.EmailField(unique=True)
    preferred_language = models.CharField(
        max_length=2,
        choices=Language.choices,
        default=Language.FR,
    )
    email_verified = models.BooleanField(default=False)
    verification_token_hash = models.CharField(max_length=64, blank=True)
    verification_expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.user.get_username()
