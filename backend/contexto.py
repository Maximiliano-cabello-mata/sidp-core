# [REVISION 2026-11-27] Contexto compartido de la plataforma (base, paquete, modulos) via app.state.
"""Estado compartido de la plataforma en ejecución, sin variables globales."""
from dataclasses import dataclass
from fastapi import Request
from backend.base_datos import BaseDatos


@dataclass
class Contexto:
    """Estado de la plataforma en ejecucion."""
    bd: BaseDatos
    paquete: object | None
    modulos: list


def contexto(request: Request) -> Contexto:
    """Dependencia FastAPI que devuelve el Contexto."""
    return request.app.state.contexto
