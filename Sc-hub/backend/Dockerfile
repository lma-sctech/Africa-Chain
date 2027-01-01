FROM python:3.12-slim AS base
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -q -r requirements.txt
FROM base AS tests
COPY . .
USER 10001

FROM base AS runtime
COPY --exclude=hub/test*.py . .
USER 10001
