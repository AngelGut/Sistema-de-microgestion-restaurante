"""
app/routers/asistente.py

ENDPOINT ASISTENTE IA (Solo Admin)
POST /api/asistente/consultar - consulta de solo lectura sobre métricas del restaurante
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.models import Usuario
from app.services.asistente_service import consultar
from app.services.ia_provider import (
    IANoConfiguradaError,
    IAProvider,
    IARespuestaInvalidaError,
    IAServicioNoDisponibleError,
    obtener_provider,
)
from app.utils.security import require_admin

router = APIRouter(prefix="/asistente", tags=["asistente"])


class ConsultaAsistenteRequest(BaseModel):
    pregunta: str = Field(..., min_length=1, max_length=500)
    periodo: str = "hoy"


class ConsultaAsistenteResponse(BaseModel):
    respuesta: str
    periodo: str
    datos_referencia: dict


def get_ia_provider() -> IAProvider:
    """Dependencia FastAPI que entrega el proveedor de IA configurado."""
    return obtener_provider()


@router.post(
    "/consultar",
    response_model=ConsultaAsistenteResponse,
    summary="Consultar asistente de IA",
    description="Consulta de solo lectura sobre indicadores del restaurante (solo admin).",
)
def consultar_asistente_endpoint(
    body: ConsultaAsistenteRequest,
    db: Session = Depends(get_db),
    _admin: Usuario = Depends(require_admin),
    provider: IAProvider = Depends(get_ia_provider),
):
    try:
        return consultar(
            db,
            pregunta=body.pregunta,
            periodo=body.periodo,
            provider=provider,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Parámetros de consulta inválidos: revisa la pregunta y el período ('hoy', 'semana' o 'mes').",
        )
    except IANoConfiguradaError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El asistente no está configurado",
        )
    except IAServicioNoDisponibleError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El servicio de IA no está disponible, intenta de nuevo en unos minutos",
        )
    except IARespuestaInvalidaError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="El asistente no pudo generar una respuesta válida",
        )
