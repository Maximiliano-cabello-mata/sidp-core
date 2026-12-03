# [REVISION 2026-11-27] Medicion de CPU, memoria y disco para la admision cooperativa de tareas (psutil).
"""Admisión cooperativa: medir antes de aceptar trabajo, no limitar el SO."""
import shutil
import psutil
from contratos.infraestructura import Telemetria


def medir(directorio):
    """Telemetria actual del equipo (CPU %, memoria y disco libres en MB)."""
    return Telemetria(cpu_porcentaje=psutil.cpu_percent(interval=0.1),
                      memoria_disponible_mb=psutil.virtual_memory().available // 2**20,
                      disco_libre_mb=shutil.disk_usage(directorio).free // 2**20,
                      nucleos=psutil.cpu_count() or 1,
                      memoria_total_mb=psutil.virtual_memory().total // 2**20)
