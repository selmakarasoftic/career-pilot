import os

import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import decode_access_token


MCP_ACCESS_TOKEN_ENV = "CAREERPILOT_MCP_ACCESS_TOKEN"


class MCPAuthenticationError(ValueError):
    pass


def resolve_mcp_user(db: Session) -> User:
    token = os.getenv(MCP_ACCESS_TOKEN_ENV)
    if not token:
        raise MCPAuthenticationError("MCP authentication token is missing")

    try:
        payload = decode_access_token(token)
        subject = payload.get("sub")
        expires_at = payload.get("exp")
        if subject is None or expires_at is None:
            raise jwt.InvalidTokenError("Token must contain sub and exp")
        user_id = int(subject)
    except (jwt.PyJWTError, TypeError, ValueError, RuntimeError):
        raise MCPAuthenticationError(
            "MCP authentication token is invalid or expired"
        ) from None

    user = db.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise MCPAuthenticationError(
            "MCP authentication token does not resolve to a user"
        )
    return user
