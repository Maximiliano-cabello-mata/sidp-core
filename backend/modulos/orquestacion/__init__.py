# [REVISION 2026-11-27] Rutas de la cola de tareas tecnicas (dispositivos, tareas, politicas, latidos).
"""Módulo orquestación: cola de tareas técnicas entre cerebro, operador y agentes."""
from fastapi import APIRouter, Depends, HTTPException, Request
from backend.modulos import Modulo
from backend.modulos.orquestacion.almacen import MIGRACIONES, Almacen, Conflicto, Saturada
from backend.seguridad import requiere
from contratos.infraestructura import CambiarPolitica, Renovacion, Telemetria
from contratos.v1 import Dispositivo, NuevaTarea, Resultado

rutas = APIRouter(prefix="/api/v1", tags=["orquestación"])


def obtener_almacen(request: Request) -> Almacen:
    """Dependencia: el Almacen de app.state."""
    return request.app.state.almacen


def ejecutar(funcion, *args):
    """Traduce Saturada/Conflicto a 429/409."""
    try:
        return funcion(*args)
    except Saturada as error:
        raise HTTPException(429, str(error), headers={'Retry-After': '10'}) from error
    except Conflicto as error:
        raise HTTPException(409, str(error)) from error


@rutas.post("/dispositivos/registro")
def registrar(datos: Dispositivo, actor=Depends(requiere("agente")), cola=Depends(obtener_almacen)):
    """Registra el dispositivo del agente."""
    cola.registrar(actor['id'], datos.capacidades, datos.protocolo_recursos)
    return {"id": actor['id'], "estado": "registrado"}


@rutas.post("/tareas")
def crear(datos: NuevaTarea, actor=Depends(requiere("admin", "cerebro")), cola=Depends(obtener_almacen)):
    """Crea una tarea idempotente por clave."""
    return ejecutar(cola.crear, actor['id'], datos)


@rutas.get("/tareas")
def listar(actor=Depends(requiere("admin", "cerebro")), cola=Depends(obtener_almacen)):
    """Ultimas tareas visibles para el actor."""
    return cola.listar(actor)


@rutas.get("/tareas/resumen")
def resumen(actor=Depends(requiere('admin')), cola=Depends(obtener_almacen)):
    """Resumen de la cola y limites (admin)."""
    with cola.bd.conexion() as db:
        return {'estados': [dict(f) for f in db.execute('SELECT * FROM resumen_cola')],
                'limites': cola.politica.model_dump()}


@rutas.get("/tareas/{identificador}")
def consultar(identificador: str, actor=Depends(requiere("admin", "cerebro")), cola=Depends(obtener_almacen)):
    try:
        return cola.consultar(actor, identificador)
    except Conflicto as error:
        raise HTTPException(404, str(error)) from error


@rutas.post("/tareas/reclamar")
def reclamar(actor=Depends(requiere("agente")), cola=Depends(obtener_almacen)):
    """El agente reclama la siguiente tarea compatible."""
    return ejecutar(cola.reclamar, actor['id'])


@rutas.post("/tareas/{identificador}/resultado")
def completar(identificador: str, datos: Resultado, actor=Depends(requiere("agente")), cola=Depends(obtener_almacen)):
    """El agente entrega el resultado de su reserva."""
    return ejecutar(cola.completar, actor['id'], identificador, datos)


@rutas.post('/dispositivos/latido')
def latido(datos: Telemetria, actor=Depends(requiere('agente')), cola=Depends(obtener_almacen)):
    """Telemetria del agente; devuelve su politica."""
    return ejecutar(cola.latido, actor['id'], datos)


@rutas.get('/dispositivos/politica')
def politica(actor=Depends(requiere('agente')), cola=Depends(obtener_almacen)):
    """Politica vigente del agente."""
    return cola.politica_nodo(actor['id'])


@rutas.get('/equipos')
def equipos(actor=Depends(requiere('admin')), cola=Depends(obtener_almacen)):
    """Equipos unidos con sus recursos y el trabajo que han hecho (ADR-026)."""
    return cola.equipos()


@rutas.get('/dispositivos')
def dispositivos(actor=Depends(requiere('admin')), cola=Depends(obtener_almacen)):
    """Dispositivos con su politica (admin)."""
    with cola.bd.conexion() as db:
        equipos = db.execute('SELECT id,ultimo,recursos FROM dispositivos ORDER BY id').fetchall()
        # [REVISION-OPTIMIZAR] (baja) Usa el metodo privado cola._politica y una consulta por dispositivo (N+1).
        return [{**dict(equipo), **cola._politica(db, equipo['id'])} for equipo in equipos]


@rutas.put('/dispositivos/{dispositivo}/politica')
def configurar(dispositivo: str, datos: CambiarPolitica, actor=Depends(requiere('admin')), cola=Depends(obtener_almacen)):
    """Cambia la politica de un dispositivo con control optimista (admin)."""
    return ejecutar(cola.cambiar_politica, actor['id'], dispositivo, datos)


@rutas.post('/tareas/{identificador}/renovar')
def renovar(identificador: str, datos: Renovacion, actor=Depends(requiere('agente')), cola=Depends(obtener_almacen)):
    """Extiende la reserva de una tarea en curso."""
    return ejecutar(cola.renovar, actor['id'], identificador, datos.reserva)


def iniciar(app, ctx):
    """Crea el Almacen al arrancar la plataforma."""
    app.state.almacen = Almacen(ctx.bd)


MODULO = Modulo("orquestacion", "1.0", "Cola durable de tareas técnicas", MIGRACIONES, rutas,
                depende=("identidad", "mensajeria"), al_iniciar=iniciar)

