"""Reloj real, en hora de Costa Rica."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

ZONA_COSTA_RICA = ZoneInfo("America/Costa_Rica")


class RelojDelSistema:
    def ahora(self) -> datetime:
        # El dominio trabaja con horas locales sin zona: el sistema opera en un
        # solo huso horario y asi se comparan con los horarios del laboratorio.
        return datetime.now(ZONA_COSTA_RICA).replace(tzinfo=None)
