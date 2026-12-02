"""Pruebas unitarias de reglas de dominio, excepciones, Argon2id y JWT."""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.domain.exceptions import AuthenticationError, AuthorizationError, BusinessRuleError
from app.domain.rules import validar_politica_password
from app.infrastructure.security.jwt_provider import (
    JWT_ALG,
    JWT_SECRET,
    create_access_token,
    create_recovery_token,
    decode_and_validate_token,
)
from app.infrastructure.security.password_hasher import (
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_password,
)


def test_politica_password_acepta_12_o_mas_caracteres():
    validar_politica_password("ClaveSegura123!")


@pytest.mark.parametrize("clave_invalida", ["", "12345678901", "corta"])
def test_politica_password_rechaza_menos_de_12_caracteres(clave_invalida):
    with pytest.raises(BusinessRuleError):
        validar_politica_password(clave_invalida)


def test_hashing_argon2id_y_verificacion():
    secreto = "MiClaveSecreta2026!"
    hashed = hash_password(secreto)
    assert hashed.startswith("$argon2id$")
    assert hashed != secreto
    assert verify_password(secreto, hashed) is True
    assert verify_password("ClaveIncorrecta2026!", hashed) is False


def test_tokens_opacos_y_sha256():
    t1 = generate_opaque_token()
    t2 = generate_opaque_token()
    assert t1 != t2
    assert len(hash_token(t1)) == 64


def test_access_jwt_valido_y_claims():
    token = create_access_token(user_id=7, rol="admin_panol", token_version=1)
    payload = decode_and_validate_token(token, expected_type="access")
    assert payload["sub"] == "7"
    assert payload["rol"] == "admin_panol"
    assert payload["type"] == "access"


def test_jwt_rechaza_proposito_cruzado():
    recovery_token, _, _ = create_recovery_token(user_id=7, token_version=1)
    with pytest.raises(AuthenticationError, match="Propósito de token inválido"):
        decode_and_validate_token(recovery_token, expected_type="access")


def test_jwt_rechaza_token_expirado():
    expirado = jwt.encode(
        {
            "sub": "1",
            "ver": 1,
            "type": "access",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
        },
        JWT_SECRET,
        algorithm=JWT_ALG,
    )
    with pytest.raises(AuthenticationError, match="expirado"):
        decode_and_validate_token(expirado, expected_type="access")


def test_jwt_rechaza_firma_adulterada():
    token = create_access_token(user_id=1, rol="solicitante", token_version=1)
    adulterado = token[:-4] + "abcd"
    with pytest.raises(AuthenticationError, match="inválido"):
        decode_and_validate_token(adulterado, expected_type="access")