from dataclasses import dataclass

import jwt

from app.core.config import Settings


class InvalidTokenError(Exception):
    pass


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    organization_id: str
    profile_id: str


_REQUIRED_CLAIMS = ("sub", "organization_id", "profile_id", "exp")


def decode_access_token(token: str, settings: Settings) -> AuthenticatedUser:
    """Verify the token and return the caller's identity and tenant.

    Tenant (organization and profile) comes only from verified claims, never from
    request input, so a caller cannot write into another tenant.
    """
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"require": list(_REQUIRED_CLAIMS)},
        )
    except jwt.PyJWTError as error:
        raise InvalidTokenError(str(error)) from error

    return AuthenticatedUser(
        user_id=str(claims["sub"]),
        organization_id=str(claims["organization_id"]),
        profile_id=str(claims["profile_id"]),
    )
