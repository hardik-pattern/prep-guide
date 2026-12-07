"""Mint a JWT for local development: uv run python -m scripts.create_dev_token --org acme --profile pi"""

import argparse
from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", default="dev-user")
    parser.add_argument("--org", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--hours", type=int, default=12)
    arguments = parser.parse_args()

    settings = get_settings()
    claims = {
        "sub": arguments.user,
        "organization_id": arguments.org,
        "profile_id": arguments.profile,
        "exp": datetime.now(UTC) + timedelta(hours=arguments.hours),
    }
    print(jwt.encode(claims, settings.jwt_secret, algorithm=settings.jwt_algorithm))


if __name__ == "__main__":
    main()
