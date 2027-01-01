FROM python:3.12-slim AS tunnel
RUN apt-get update && apt-get install -y --no-install-recommends openssh-client && rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
COPY tunnel.py /app/infra/tunnel.py
CMD ["python","-u","infra/tunnel.py"]

FROM python:3.12-slim AS tools
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 socat && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir playwright==1.66.1 ruff==0.17.8 tzdata \
 && playwright install --with-deps chromium --only-shell && rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["sh","-ec","socat TCP-LISTEN:3170,bind=127.0.0.1,reuseaddr,fork TCP:web:3000 & exec \"$@\"","tools"]
CMD ["python","tests/check.py"]

