from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

import pytest
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import override_settings
from rest_framework.test import APIClient

from apps.accounts.models import AccountProfile

User = get_user_model()


def csrf_client() -> tuple[APIClient, dict[str, str]]:
    client = APIClient(enforce_csrf_checks=True)
    response = client.get("/api/v1/accounts/csrf/")
    assert response.status_code == 200
    return client, {"HTTP_X_CSRFTOKEN": response.json()["csrfToken"]}


@pytest.mark.django_db
@override_settings(
    PUBLIC_ACCOUNTS_ENABLED=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    FRONTEND_BASE_URL="http://localhost:3000",
)
def test_registration_requires_csrf_and_verification_before_login():
    client, headers = csrf_client()
    data = {
        "username": "new-member",
        "email": "Member@Example.com",
        "password": "Safe-Password-9082",
        "preferred_language": "fr",
    }

    rejected = APIClient(enforce_csrf_checks=True).post(
        "/api/v1/accounts/register/",
        data,
        format="json",
    )
    response = client.post("/api/v1/accounts/register/", data, format="json", **headers)

    assert rejected.status_code == 403
    assert response.status_code == 201
    user = User.objects.get(username="new-member")
    profile = user.account_profile
    assert user.is_active is False
    assert profile.email_normalized == "member@example.com"
    assert len(mail.outbox) == 1
    assert "http://localhost:3000/fr/compte/verifier?" in mail.outbox[0].body

    login_client, login_headers = csrf_client()
    denied = login_client.post(
        "/api/v1/accounts/session/",
        {"identifier": "new-member", "password": data["password"]},
        format="json",
        **login_headers,
    )
    assert denied.status_code == 400


@pytest.mark.django_db
@override_settings(
    PUBLIC_ACCOUNTS_ENABLED=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    FRONTEND_BASE_URL="http://localhost:3000",
)
def test_email_verification_is_single_use_and_account_accepts_username_or_email():
    client, headers = csrf_client()
    response = client.post(
        "/api/v1/accounts/register/",
        {
            "username": "member-two",
            "email": "member-two@example.com",
            "password": "Safe-Password-9082",
        },
        format="json",
        **headers,
    )
    assert response.status_code == 201
    link = re.search(r"http://localhost:3000/fr/compte/verifier\?(\S+)", mail.outbox[0].body)
    assert link is not None
    query = parse_qs(urlparse(f"?{link.group(1)}").query)

    verify_client, verify_headers = csrf_client()
    confirmed = verify_client.post(
        "/api/v1/accounts/verification/confirm/",
        {"uid": query["uid"][0], "token": query["token"][0]},
        format="json",
        **verify_headers,
    )
    repeated = verify_client.post(
        "/api/v1/accounts/verification/confirm/",
        {"uid": query["uid"][0], "token": query["token"][0]},
        format="json",
        **verify_headers,
    )
    assert confirmed.status_code == 200
    assert repeated.status_code == 400

    user = User.objects.get(username="member-two")
    assert user.is_active is True
    assert user.account_profile.email_verified is True
    for identifier in ("member-two", "MEMBER-TWO@example.com"):
        login_client, login_headers = csrf_client()
        logged_in = login_client.post(
            "/api/v1/accounts/session/",
            {"identifier": identifier, "password": "Safe-Password-9082"},
            format="json",
            **login_headers,
        )
        assert logged_in.status_code == 200
        assert logged_in.json()["username"] == "member-two"
        assert "sessionid" in login_client.cookies
        profile = login_client.get("/api/v1/accounts/me/")
        assert profile.status_code == 200
        changed = login_client.patch(
            "/api/v1/accounts/me/",
            {"preferred_language": "ar"},
            format="json",
            HTTP_X_CSRFTOKEN=login_client.cookies["csrftoken"].value,
        )
        assert changed.status_code == 200
        assert changed.json()["preferred_language"] == "ar"
        logged_out = login_client.delete(
            "/api/v1/accounts/session/",
            HTTP_X_CSRFTOKEN=login_client.cookies["csrftoken"].value,
        )
        assert logged_out.status_code == 204
        assert "sessionid" in logged_out.cookies, {
            "headers": dict(logged_out.items()),
            "client_session": login_client.cookies.get("sessionid"),
        }
        assert login_client.get("/api/v1/accounts/me/").status_code == 403


@pytest.mark.django_db
@override_settings(
    PUBLIC_ACCOUNTS_ENABLED=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    FRONTEND_BASE_URL="http://localhost:3000",
)
def test_password_reset_is_enumeration_resistant_and_token_is_single_use():
    user = User.objects.create_user(
        username="reset-member",
        email="reset@example.com",
        password="Old-Safe-Password-9082",
        is_active=True,
    )
    AccountProfile.objects.create(
        user=user,
        email_normalized=user.email,
        email_verified=True,
    )
    client, headers = csrf_client()
    known = client.post(
        "/api/v1/accounts/password-reset/",
        {"email": user.email},
        format="json",
        **headers,
    )
    unknown = client.post(
        "/api/v1/accounts/password-reset/",
        {"email": "absent@example.com"},
        format="json",
        **headers,
    )
    assert known.status_code == unknown.status_code == 202
    assert known.json() == unknown.json()
    uid, token = re.search(r"[?&]uid=([^&]+)&token=([^\s]+)", mail.outbox[0].body).groups()

    confirmed = client.post(
        "/api/v1/accounts/password-reset/confirm/",
        {"uid": uid, "token": token, "password": "New-Safe-Password-9082"},
        format="json",
        **headers,
    )
    replayed = client.post(
        "/api/v1/accounts/password-reset/confirm/",
        {"uid": uid, "token": token, "password": "Other-Safe-Password-9082"},
        format="json",
        **headers,
    )
    user.refresh_from_db()
    assert confirmed.status_code == 200
    assert replayed.status_code == 400
    assert user.check_password("New-Safe-Password-9082")


@pytest.mark.django_db
@override_settings(PUBLIC_ACCOUNTS_ENABLED=True)
def test_staff_users_cannot_authenticate_through_public_account_api():
    User.objects.create_superuser("admin", "admin@example.com", "Safe-Password-9082")
    client, headers = csrf_client()

    response = client.post(
        "/api/v1/accounts/session/",
        {"identifier": "admin", "password": "Safe-Password-9082"},
        format="json",
        **headers,
    )

    assert response.status_code == 400
    assert "sessionid" not in client.cookies


@pytest.mark.django_db
@override_settings(PUBLIC_ACCOUNTS_ENABLED=False)
def test_account_api_is_closed_when_feature_flag_is_off():
    response = APIClient().get("/api/v1/accounts/csrf/")
    assert response.status_code == 404
