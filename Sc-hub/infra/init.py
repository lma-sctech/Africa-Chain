import secrets
from pathlib import Path

with Path(".env").open("x") as env:
    for key in ("SECRET_KEY", "POSTGRES_PASSWORD", "RUNNER_TOKEN", "INITIAL_PASSWORD"):
        print(key, secrets.token_urlsafe(48), sep="=", file=env)
