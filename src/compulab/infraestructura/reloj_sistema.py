from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

ZONA_COSTA_RICA = ZoneInfo("America/Costa_Rica")


class RelojDelSistema:
    def ahora(self) -> datetime:
        return datetime.now(ZONA_COSTA_RICA).replace(tzinfo=None)
