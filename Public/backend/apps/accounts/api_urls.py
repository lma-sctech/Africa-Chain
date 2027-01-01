from django.urls import path

from apps.accounts.api_views import (
    CsrfTokenView,
    CurrentAccountView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RegisterView,
    SessionView,
    VerificationConfirmView,
    VerificationEmailView,
)

urlpatterns = [
    path("csrf/", CsrfTokenView.as_view(), name="account-csrf"),
    path("register/", RegisterView.as_view(), name="account-register"),
    path("session/", SessionView.as_view(), name="account-session"),
    path("me/", CurrentAccountView.as_view(), name="account-current"),
    path("verification/send/", VerificationEmailView.as_view(), name="account-verification-send"),
    path(
        "verification/confirm/",
        VerificationConfirmView.as_view(),
        name="account-verification-confirm",
    ),
    path("password-reset/", PasswordResetRequestView.as_view(), name="account-password-reset"),
    path(
        "password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="account-password-reset-confirm",
    ),
]
