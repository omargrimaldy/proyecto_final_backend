"""Emisión y validación de Access JWT y Recovery JWT de propósito exclusivo."""
import os
import uuid
from datetime import datetime, timedelta, timezone

import jwt

from app.domain.exceptions import AuthenticationError

JWT_SECRET = os.getenv("JWT_SECRET_KEY", "dev_secret_key_change_in_production_32chars")
JWT_ALG = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_MIN = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
RECOVERY_MIN = int(os.getenv("RECOVERY_TOKEN_EXPIRE_MINUTES", "15"))


def create_access_token(user_id: int, rol: str, token_version: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "rol": rol,
        "ver": token_version,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_MIN),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def create_recovery_token(user_id: int, token_version: int) -> tuple[str, str, datetime]:
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=RECOVERY_MIN)
    jti = str(uuid.uuid4())
    payload = {
        "sub": str(user_id),
        "ver": token_version,
        "jti": jti,
        "type": "recovery",
        "iat": now,
        "exp": exp,
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)
    return token, jti, exp


def decode_and_validate_token(token: str, expected_type: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("El token ha expirado.")
    except jwt.InvalidTokenError:
        raise AuthenticationError("Token inválido o alterado.")

    if payload.get("type") != expected_type:
        raise AuthenticationError("Propósito de token inválido.")
    if "sub" not in payload or "ver" not in payload:
        raise AuthenticationError("Token incompleto.")
    return payload