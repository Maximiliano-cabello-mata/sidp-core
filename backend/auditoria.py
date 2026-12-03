# [REVISION 2026-11-27] Bitacora de auditoria escrita en la misma transaccion que el cambio.
"""Bitácora de cambios. Se escribe en la misma transacción que el cambio auditado."""
import json
import time


def anotar(db, actor, accion, objeto, detalle=None):
    """Inserta una fila de auditoria (fecha, actor, accion, objeto, detalle JSON)."""
    db.execute("INSERT INTO auditoria(fecha,actor,accion,objeto,detalle) VALUES(?,?,?,?,?)",
               (time.time(), actor, accion, str(objeto), json.dumps(detalle, ensure_ascii=False) if detalle else None))
