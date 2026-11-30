from __future__ import annotations

import logging

_bitacora = logging.getLogger("compulab.notificaciones")


class NotificadorRegistro:
    def notificar(self, destinatario_id: str, asunto: str, mensaje: str) -> None:
        _bitacora.info("para=%s asunto=%s mensaje=%s", destinatario_id, asunto, mensaje)
