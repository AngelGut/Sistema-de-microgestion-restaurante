"""
app/utils/security.py

Dependencias FastAPI para proteger endpoints con JWT.
Usa el mismo esquema de token que app/services/usuario_service.py
(usuario_id, rol, exp, iat firmados con SECRET_KEY).
"""

import os
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models import Usuario

SECRET_KEY = os.getenv(
    "SECRET_KEY", "clave-super-secreta-cambiar-en-produccion"
)
ALGORITHM = "HS256"

bearer_scheme = HTTPBearer(auto_error=False)


def decode_token(token: str) -> dict:
    """Decodifica y valida un JWT. Lanza 401 si es inválido o expiró."""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    """Dependency: resuelve el usuario autenticado a partir del header Authorization."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No autenticado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_token(credentials.credentials)
    usuario = db.query(Usuario).filter(Usuario.id == payload.get("usuario_id")).first()

    if not usuario or not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no válido",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return usuario


def require_admin(usuario: Usuario = Depends(get_current_user)) -> Usuario:
    """Dependency: exige que el usuario autenticado tenga rol admin."""
    if usuario.rol != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Requiere rol admin",
        )
    return usuario


def require_admin_o_cajero(usuario: Usuario = Depends(get_current_user)) -> Usuario:
    """Dependency: exige que el usuario autenticado tenga rol admin o cajero."""
    if usuario.rol not in ("admin", "cajero"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Requiere rol admin o cajero",
        )
    return usuario
