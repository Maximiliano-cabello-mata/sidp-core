# [REVISION 2026-11-27] Contratos de infraestructura: telemetria, politica de nodo, eventos y su regla de bloqueo.
"""Contratos de infraestructura aditivos v1. Sin dependencias de red o persistencia."""
# [REVISION-MUERTO] Literal se importa y no se usa.
from typing import Literal
from pydantic import Field
from contratos.v1 import Contrato


class Telemetria(Contrato):
    """Muestra de recursos del nodo."""
    cpu_porcentaje: float = Field(ge=0, le=100, allow_inf_nan=False)
    memoria_disponible_mb: int = Field(ge=0)
    disco_libre_mb: int = Field(ge=0)
    # Capacidad total del equipo: la plataforma muestra qué ofrece cada PC (ADR-026).
    nucleos: int | None = Field(default=None, ge=1, le=4096)
    memoria_total_mb: int | None = Field(default=None, ge=0)


class PoliticaNodo(Contrato):
    """Limites de admision de un nodo."""
    pausado: bool = False
    cpu_maxima: float = Field(default=85, ge=1, le=100, allow_inf_nan=False)
    memoria_minima_mb: int = Field(default=256, ge=0, le=1048576)
    disco_minimo_mb: int = Field(default=200, ge=0, le=1048576)


class CambiarPolitica(Contrato):
    """Cambio con revision esperada."""
    revision_esperada: int = Field(ge=0)
    politica: PoliticaNodo


class Renovacion(Contrato):
    """Renovacion de una reserva."""
    reserva: str = Field(min_length=1, max_length=64)


class Evento(Contrato):
    """Evento del outbox."""
    id: str
    secuencia: int = Field(gt=0)
    tipo: str
    correlacion: str
    propietario: str
    fecha: float
    datos: dict


class LoteEventos(Contrato):
    """Lote de eventos con cursor siguiente."""
    eventos: list[Evento]
    siguiente: int = Field(ge=0)


def motivo_bloqueo(telemetria: Telemetria, politica: PoliticaNodo):
    """Motivo por el que el nodo no debe aceptar trabajo, o None."""
    if politica.pausado:
        return 'pausado'
    if telemetria.cpu_porcentaje >= politica.cpu_maxima:
        return 'cpu'
    if telemetria.memoria_disponible_mb < politica.memoria_minima_mb:
        return 'memoria'
    if telemetria.disco_libre_mb < politica.disco_minimo_mb:
        return 'disco'
    return None
