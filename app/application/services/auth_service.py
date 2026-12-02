import os
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.domain.enums import RolUsuario
from app.domain.exceptions import AuthenticationError, ConflictError
from app.domain.rules import validar_politica_password
from app.infrastructure.models.models import (
    RecoveryTokenModel,
    RefreshTokenModel,
    UsuarioModel,
)
from app.infrastructure.security.jwt_provider import (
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

REFRESH_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
MAX_INTENTOS = 5
BLOQUEO_MINUTOS = 10


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def registrar(self, email: str, nombre: str, password: str) -> UsuarioModel:
        validar_politica_password(password)
        existe = self.db.scalar(
            select(UsuarioModel).where(UsuarioModel.email == email.lower().strip())
        )
        if existe:
            raise ConflictError("El correo electrónico ya se encuentra registrado.")

        nuevo = UsuarioModel(
            email=email.lower().strip(),
            nombre=nombre.strip(),
            password_hash=hash_password(password),
            rol=RolUsuario.SOLICITANTE.value,
        )
        self.db.add(nuevo)
        self.db.commit()
        self.db.refresh(nuevo)
        return nuevo

    def login(self, email: str, password: str) -> tuple[str, str, UsuarioModel]:
        now = datetime.now(timezone.utc)
        user = self.db.scalar(
            select(UsuarioModel).where(UsuarioModel.email == email.lower().strip())
        )

        if not user or not user.activo:
            raise AuthenticationError("Credenciales inválidas.")

        if user.bloqueado_hasta and _as_utc(user.bloqueado_hasta) > now:
            raise AuthenticationError(
                "Cuenta bloqueada temporalmente por múltiples intentos fallidos."
            )

        if not verify_password(password, user.password_hash):
            user.intentos_fallidos += 1
            if user.intentos_fallidos >= MAX_INTENTOS:
                user.bloqueado_hasta = now + timedelta(minutes=BLOQUEO_MINUTOS)
            self.db.commit()
            raise AuthenticationError("Credenciales inválidas.")

        user.intentos_fallidos = 0
        user.bloqueado_hasta = None

        access = create_access_token(user.id, user.rol, user.token_version)
        raw_refresh = generate_opaque_token()
        familia_id = str(uuid.uuid4())

        self.db.add(
            RefreshTokenModel(
                usuario_id=user.id,
                token_hash=hash_token(raw_refresh),
                familia_id=familia_id,
                expira_en=now + timedelta(days=REFRESH_DAYS),
            )
        )
        self.db.commit()
        return access, raw_refresh, user

    def refrescar(self, raw_refresh: str) -> tuple[str, str]:
        now = datetime.now(timezone.utc)
        t_hash = hash_token(raw_refresh)
        stored = self.db.scalar(
            select(RefreshTokenModel).where(RefreshTokenModel.token_hash == t_hash)
        )

        if not stored:
            raise AuthenticationError("Refresh token inválido.")

        if stored.revocado:
            self.db.execute(
                update(RefreshTokenModel)
                .where(RefreshTokenModel.familia_id == stored.familia_id)
                .values(revocado=True)
            )
            self.db.commit()
            raise AuthenticationError(
                "Reutilización de token detectada. Sesión revocada por seguridad."
            )

        if _as_utc(stored.expira_en) <= now:
            stored.revocado = True
            self.db.commit()
            raise AuthenticationError("Refresh token expirado.")

        user = self.db.get(UsuarioModel, stored.usuario_id)
        if not user or not user.activo:
            raise AuthenticationError("Usuario inactivo o inexistente.")

        nuevo_raw = generate_opaque_token()
        nuevo_hash = hash_token(nuevo_raw)
        stored.revocado = True
        stored.reemplazado_por = nuevo_hash

        self.db.add(
            RefreshTokenModel(
                usuario_id=user.id,
                token_hash=nuevo_hash,
                familia_id=stored.familia_id,
                expira_en=now + timedelta(days=REFRESH_DAYS),
            )
        )
        self.db.commit()

        nuevo_access = create_access_token(user.id, user.rol, user.token_version)
        return nuevo_access, nuevo_raw

    def logout(self, raw_refresh: str) -> None:
        t_hash = hash_token(raw_refresh)
        stored = self.db.scalar(
            select(RefreshTokenModel).where(RefreshTokenModel.token_hash == t_hash)
        )
        if stored:
            stored.revocado = True
            self.db.commit()

    def solicitar_recuperacion(self, email: str) -> str | None:
        user = self.db.scalar(
            select(UsuarioModel).where(UsuarioModel.email == email.lower().strip())
        )
        if not user or not user.activo:
            return None

        self.db.execute(
            update(RecoveryTokenModel)
            .where(
                RecoveryTokenModel.usuario_id == user.id,
                RecoveryTokenModel.usado.is_(False),
            )
            .values(usado=True)
        )

        token, jti, exp = create_recovery_token(user.id, user.token_version)
        self.db.add(
            RecoveryTokenModel(usuario_id=user.id, jti=jti, expira_en=exp, usado=False)
        )
        self.db.commit()
        return token

    def restablecer_password(self, recovery_jwt: str, nueva_password: str) -> None:
        validar_politica_password(nueva_password)
        payload = decode_and_validate_token(recovery_jwt, expected_type="recovery")

        user_id = int(payload["sub"])
        jti = payload.get("jti")
        if not jti:
            raise AuthenticationError("Token de recuperación malformado.")

        registro = self.db.scalar(
            select(RecoveryTokenModel).where(RecoveryTokenModel.jti == jti)
        )
        if not registro or registro.usado or _as_utc(registro.expira_en) <= datetime.now(timezone.utc):
            raise AuthenticationError("Token de recuperación inválido, expirado o ya utilizado.")

        user = self.db.get(UsuarioModel, user_id)
        if not user or user.token_version != payload.get("ver"):
            raise AuthenticationError("Token de recuperación invalidado.")

        user.password_hash = hash_password(nueva_password)
        registro.usado = True
        user.token_version += 1
        self.db.execute(
            update(RefreshTokenModel)
            .where(RefreshTokenModel.usuario_id == user.id)
            .values(revocado=True)
        )
        self.db.commit()