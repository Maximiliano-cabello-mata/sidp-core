# [REVISION 2026-11-27] Contratos publicos v1 (campos extra y versiones desconocidas se rechazan).
"""Contratos públicos v1. Campos adicionales y versiones desconocidas se rechazan."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

# Catálogo cerrado de capacidades. Agregar una capacidad es un cambio de contrato.
Capacidad = Literal["diagnostico.echo"]
Rol = Literal["agente", "cerebro"]
NOMBRE = r"^[a-z0-9][a-z0-9-]{0,39}$"


class Contrato(BaseModel):
    """Base de los contratos (extra='forbid', version=1)."""
    model_config = ConfigDict(extra="forbid")
    version: Literal[1] = 1


class Dispositivo(Contrato):
    """Registro de un dispositivo."""
    protocolo_recursos: bool = False
    capacidades: list[Capacidad] = Field(min_length=1, max_length=16)


class NuevaTarea(Contrato):
    """Solicitud de tarea idempotente."""
    clave: str = Field(min_length=1, max_length=120)
    operacion: Capacidad = "diagnostico.echo"
    mensaje: str = Field(default="SIDP operativo", max_length=500)
    # Identidad del agente que debe ejecutarla; None = cualquiera con la capacidad.
    destino: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]{0,63}$")


class Resultado(Contrato):
    """Resultado de una reserva."""
    reserva: str
    mensaje: str = Field(max_length=500)


class SolicitudIngreso(Contrato):
    """Un proceso pide identidad. La prueba HMAC demuestra que tiene el paquete de instalación."""
    instalacion: str = Field(max_length=64)
    equipo: str = Field(pattern=NOMBRE)
    rol: Rol
    token_resumen: str = Field(pattern=r"^[0-9a-f]{64}$")
    sello: int
    invitacion: str | None = Field(default=None, max_length=64)
    prueba: str = Field(pattern=r"^[0-9a-f]{64}$")

    def firmable(self):
        """Datos que firma la prueba HMAC (todo menos 'prueba')."""
        return self.model_dump(exclude={"prueba"})


class NuevaInvitacion(Contrato):
    """Parametros de una invitacion."""
    rol: Rol = "agente"
    horas: int = Field(default=24, ge=1, le=168)

