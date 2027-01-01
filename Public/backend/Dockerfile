FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Développement : outils de qualité en plus, code monté par Docker Compose.
FROM base AS dev

COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY . .

EXPOSE 8000

# Production : dépendances d'exécution seules, utilisateur non root.
# Les migrations ne sont pas lancées au démarrage : elles relèvent du déploiement.
FROM base AS prod

COPY . .

# La clé factice ne sert qu'à collectstatic et n'est pas conservée dans l'image.
RUN DJANGO_SECRET_KEY=collectstatic-build-only DJANGO_DEBUG=false \
    python manage.py collectstatic --noinput \
    && useradd --system --uid 10001 --create-home app \
    && chown -R app /app/staticfiles

USER app

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
