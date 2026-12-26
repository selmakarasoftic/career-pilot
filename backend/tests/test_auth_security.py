from datetime import timedelta

import jwt
import pytest

from app.config import settings
from app.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


@pytest.fixture
def jwt_secret(monkeypatch: pytest.MonkeyPatch) -> str:
    secret = "test-only-jwt-secret-32-characters!"
    monkeypatch.setattr(settings, "jwt_secret_key", secret)
    return secret


def test_password_hashing_verifies_only_the_matching_password() -> None:
    password_hash = hash_password("minimum8")

    assert password_hash != "minimum8"
    assert verify_password("minimum8", password_hash)
    assert not verify_password("different", password_hash)


def test_access_token_round_trip(jwt_secret: str) -> None:
    token = create_access_token("42")

    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert "exp" in payload
    assert "iat" in payload


def test_expired_access_token_is_rejected(jwt_secret: str) -> None:
    token = create_access_token("42", expires_delta=timedelta(seconds=-1))

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_access_token_is_rejected(jwt_secret: str) -> None:
    token = jwt.encode(
        {"sub": "42"},
        "wrong-test-key-32-characters-long!",
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(token)
