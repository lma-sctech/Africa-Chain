import pytest
from django.db import connection
from django.test import Client


@pytest.mark.django_db
def test_required_postgres_extensions_are_installed():
    with connection.cursor() as cursor:
        cursor.execute("SELECT extname FROM pg_extension")
        extensions = {row[0] for row in cursor.fetchall()}

    assert {"unaccent", "pg_trgm"} <= extensions


def test_health_endpoint_returns_ok():
    response = Client().get("/health/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_schema_endpoint_is_available():
    response = Client().get("/api/schema/")

    assert response.status_code == 200
    assert response.content.startswith(b"openapi: 3.")
