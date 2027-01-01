from __future__ import annotations

import hashlib
import logging
import secrets
from datetime import timedelta
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.http import Http404
from django.middleware.csrf import get_token
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import serializers, status
from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.accounts.api_serializers import (
    AccountProfileSerializer,
    CsrfTokenSerializer,
    EmailSerializer,
    EmailVerificationConfirmSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    RegistrationSerializer,
)
from apps.accounts.models import AccountProfile

logger = logging.getLogger(__name__)
User = get_user_model()
TOKEN_LIFETIME = timedelta(hours=24)


def require_accounts_enabled() -> None:
    if not settings.PUBLIC_ACCOUNTS_ENABLED:
        raise Http404


def account_link(path: str, params: dict[str, str], language: str) -> str:
    query = urlencode(params)
    return f"{settings.FRONTEND_BASE_URL.rstrip('/')}/{language}/compte/{path}?{query}"


def send_verification(profile: AccountProfile) -> None:
    token = secrets.token_urlsafe(32)
    profile.verification_token_hash = hashlib.sha256(token.encode()).hexdigest()
    profile.verification_expires_at = timezone.now() + TOKEN_LIFETIME
    profile.save(update_fields=["verification_token_hash", "verification_expires_at", "updated_at"])
    link = account_link(
        "verifier",
        {"uid": str(profile.user_id), "token": token},
        profile.preferred_language,
    )
    send_mail(
        "Vérifiez votre adresse e-mail — Africa-Chain",
        (
            "Ouvrez ce lien pour vérifier votre adresse e-mail :\n\n"
            f"{link}\n\nLe lien expire dans 24 heures."
        ),
        settings.DEFAULT_FROM_EMAIL,
        [profile.user.email],
        fail_silently=False,
    )


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes: list[type[BaseAuthentication]] = []

    @extend_schema(responses=CsrfTokenSerializer)
    def get(self, request):
        require_accounts_enabled()
        return Response({"csrfToken": get_token(request)})


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes: list[type[BaseAuthentication]] = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "account_register"

    @extend_schema(
        request=RegistrationSerializer,
        responses={
            201: OpenApiResponse(
                description="Un message de vérification a été envoyé si l’e-mail est joignable."
            )
        },
    )
    def post(self, request):
        require_accounts_enabled()
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=data["username"],
                    email=data["email"],
                    password=data["password"],
                    is_active=False,
                )
                profile = AccountProfile.objects.create(
                    user=user,
                    email_normalized=data["email"].lower(),
                    preferred_language=data["preferred_language"],
                )
        except IntegrityError as exc:
            raise serializers.ValidationError(
                {"email": "Cette adresse e-mail est déjà utilisée."}
            ) from exc

        try:
            send_verification(profile)
        except Exception:
            logger.exception("Impossible d’envoyer le lien de vérification du compte %s", user.pk)
        return Response(
            {"detail": "Consultez votre messagerie pour vérifier votre adresse e-mail."},
            status=status.HTTP_201_CREATED,
        )


@method_decorator(csrf_protect, name="dispatch")
class SessionView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "account_login"

    @extend_schema(request=LoginSerializer, responses={200: AccountProfileSerializer})
    def post(self, request):
        require_accounts_enabled()
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier = serializer.validated_data["identifier"].strip()
        password = serializer.validated_data["password"]
        user = User.objects.filter(username__iexact=identifier).first()
        if user is None:
            matches = list(User.objects.filter(email__iexact=identifier)[:2])
            user = matches[0] if len(matches) == 1 else None
        if user is None or user.is_staff or user.is_superuser:
            return Response(
                {"detail": "Identifiants invalides."}, status=status.HTTP_400_BAD_REQUEST
            )
        authenticated = authenticate(request, username=user.get_username(), password=password)
        if authenticated is None or not authenticated.is_active:
            return Response(
                {"detail": "Identifiants invalides."}, status=status.HTTP_400_BAD_REQUEST
            )
        try:
            profile = authenticated.account_profile
        except AccountProfile.DoesNotExist:
            return Response(
                {"detail": "Identifiants invalides."}, status=status.HTTP_400_BAD_REQUEST
            )
        if not profile.email_verified:
            return Response(
                {"detail": "Vérifiez votre adresse e-mail avant de vous connecter."},
                status=status.HTTP_403_FORBIDDEN,
            )
        login(request, authenticated)
        get_token(request)
        return Response(AccountProfileSerializer(authenticated).data)

    @method_decorator(csrf_protect)
    @extend_schema(responses={204: None})
    def delete(self, request):
        require_accounts_enabled()
        if request.user.is_authenticated and request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        logout(request)
        request.session.flush()
        request.user = AnonymousUser()
        response = Response(status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie(
            settings.SESSION_COOKIE_NAME,
            path=settings.SESSION_COOKIE_PATH,
            domain=settings.SESSION_COOKIE_DOMAIN,
            samesite=settings.SESSION_COOKIE_SAMESITE,
        )
        return response


class CurrentAccountView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=AccountProfileSerializer)
    def get(self, request):
        require_accounts_enabled()
        if request.user.is_staff or request.user.is_superuser:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(AccountProfileSerializer(request.user).data)

    @extend_schema(request=AccountProfileSerializer, responses=AccountProfileSerializer)
    def patch(self, request):
        require_accounts_enabled()
        if request.user.is_staff or request.user.is_superuser:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = AccountProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


@method_decorator(csrf_protect, name="dispatch")
class VerificationEmailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes: list[type[BaseAuthentication]] = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "account_email"

    @extend_schema(
        request=EmailSerializer,
        responses={
            202: OpenApiResponse(description="Demande traitée sans révéler l’existence du compte.")
        },
    )
    def post(self, request):
        require_accounts_enabled()
        serializer = EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        profile = (
            AccountProfile.objects.filter(
                email_normalized=email,
                email_verified=False,
                user__is_active=False,
                user__is_staff=False,
            )
            .select_related("user")
            .first()
        )
        if profile:
            try:
                send_verification(profile)
            except Exception:
                logger.exception("Impossible de renvoyer le lien de vérification")
        return Response(
            {"detail": "Si un compte doit être vérifié, un message lui a été envoyé."},
            status=status.HTTP_202_ACCEPTED,
        )


@method_decorator(csrf_protect, name="dispatch")
class VerificationConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes: list[type[BaseAuthentication]] = []

    @extend_schema(
        request=EmailVerificationConfirmSerializer,
        responses={200: OpenApiResponse(description="Adresse vérifiée.")},
    )
    def post(self, request):
        require_accounts_enabled()
        serializer = EmailVerificationConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            profile = AccountProfile.objects.select_related("user").get(user_id=int(data["uid"]))
        except (AccountProfile.DoesNotExist, ValueError):
            return Response({"detail": "Lien de vérification invalide ou expiré."}, status=400)
        digest = hashlib.sha256(data["token"].encode()).hexdigest()
        if (
            not profile.verification_token_hash
            or not secrets.compare_digest(profile.verification_token_hash, digest)
            or not profile.verification_expires_at
            or profile.verification_expires_at <= timezone.now()
        ):
            return Response({"detail": "Lien de vérification invalide ou expiré."}, status=400)
        profile.email_verified = True
        profile.verification_token_hash = ""
        profile.verification_expires_at = None
        profile.save(
            update_fields=[
                "email_verified",
                "verification_token_hash",
                "verification_expires_at",
                "updated_at",
            ]
        )
        profile.user.is_active = True
        profile.user.save(update_fields=["is_active"])
        return Response({"detail": "Adresse e-mail vérifiée. Vous pouvez vous connecter."})


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes: list[type[BaseAuthentication]] = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "account_email"

    @extend_schema(
        request=EmailSerializer,
        responses={
            202: OpenApiResponse(description="Réponse identique que le compte existe ou non.")
        },
    )
    def post(self, request):
        require_accounts_enabled()
        serializer = EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        profile = (
            AccountProfile.objects.filter(
                email_normalized=email,
                email_verified=True,
                user__is_active=True,
                user__is_staff=False,
            )
            .select_related("user")
            .first()
        )
        if profile:
            user = profile.user
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = account_link(
                "reinitialiser",
                {"uid": uid, "token": token},
                profile.preferred_language,
            )
            try:
                send_mail(
                    "Réinitialisez votre mot de passe — Africa-Chain",
                    f"Ouvrez ce lien pour choisir un nouveau mot de passe :\n\n{link}",
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
            except Exception:
                logger.exception("Impossible d’envoyer le lien de réinitialisation")
        return Response(
            {"detail": "Si un compte correspond à cette adresse, un message lui a été envoyé."},
            status=status.HTTP_202_ACCEPTED,
        )


@method_decorator(csrf_protect, name="dispatch")
class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes: list[type[BaseAuthentication]] = []

    @extend_schema(
        request=PasswordResetConfirmSerializer,
        responses={200: OpenApiResponse(description="Mot de passe mis à jour.")},
    )
    def post(self, request):
        require_accounts_enabled()
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            from django.utils.http import urlsafe_base64_decode

            user_id = urlsafe_base64_decode(data["uid"]).decode()
            user = User.objects.get(pk=user_id, is_active=True, is_staff=False)
        except (ValueError, TypeError, User.DoesNotExist):
            return Response({"detail": "Lien invalide ou expiré."}, status=400)
        if not default_token_generator.check_token(user, data["token"]):
            return Response({"detail": "Lien invalide ou expiré."}, status=400)
        user.set_password(data["password"])
        user.save(update_fields=["password"])
        return Response({"detail": "Mot de passe modifié. Vous pouvez vous connecter."})
