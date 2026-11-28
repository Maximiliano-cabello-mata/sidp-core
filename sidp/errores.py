# [REVISION 2026-11-27] Errores explicables al usuario de SIDP.
class ErrorInstalacion(RuntimeError):
    """Error explicable al usuario durante instalación o enrolamiento."""

    def __init__(self, mensaje, codigo=None):
        """Guarda el mensaje y un codigo HTTP opcional."""
        super().__init__(mensaje)
        self.codigo = codigo
