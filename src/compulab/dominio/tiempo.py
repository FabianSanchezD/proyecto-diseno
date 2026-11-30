"""Objetos de valor para manejar tiempo: franjas, semanas y meses.

Ninguna clase de este modulo consulta el reloj del sistema. El "ahora"
siempre llega desde afuera.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from decimal import Decimal

from compulab.dominio.errores import DatoInvalido, FranjaInvalida

_SEGUNDOS_POR_HORA = Decimal(3600)


def horas_de(duracion: timedelta) -> Decimal:
    """Convierte una duracion a horas exactas (Decimal)."""
    return Decimal(int(duracion.total_seconds())) / _SEGUNDOS_POR_HORA


class Franja:
    """Intervalo semiabierto [inicio, fin)."""

    __slots__ = ("_inicio", "_fin")

    def __init__(self, inicio: datetime, fin: datetime) -> None:
        if not isinstance(inicio, datetime) or not isinstance(fin, datetime):
            raise FranjaInvalida("inicio y fin deben ser fecha y hora")
        if fin <= inicio:
            raise FranjaInvalida("el fin debe ser posterior al inicio")
        self._inicio = inicio
        self._fin = fin

    @property
    def inicio(self) -> datetime:
        return self._inicio

    @property
    def fin(self) -> datetime:
        return self._fin

    @property
    def duracion(self) -> timedelta:
        return self._fin - self._inicio

    @property
    def horas(self) -> Decimal:
        return horas_de(self.duracion)

    @property
    def semana(self) -> "Semana":
        return Semana.de(self._inicio.date())

    def es_de_un_solo_dia(self) -> bool:
        return self._inicio.date() == self._fin.date()

    def se_traslapa_con(self, otra: "Franja") -> bool:
        return self._inicio < otra._fin and otra._inicio < self._fin

    def contiene(self, otra: "Franja") -> bool:
        return self._inicio <= otra._inicio and otra._fin <= self._fin

    def __eq__(self, otra: object) -> bool:
        if not isinstance(otra, Franja):
            return NotImplemented
        return (self._inicio, self._fin) == (otra._inicio, otra._fin)

    def __hash__(self) -> int:
        return hash((self._inicio, self._fin))

    def __repr__(self) -> str:
        return f"Franja({self._inicio:%Y-%m-%d %H:%M} a {self._fin:%H:%M})"


class Semana:
    """Semana calendario de lunes a domingo."""

    __slots__ = ("_lunes",)

    def __init__(self, lunes: date) -> None:
        if isinstance(lunes, datetime) or not isinstance(lunes, date):
            raise DatoInvalido("la semana se identifica con una fecha")
        if lunes.weekday() != 0:
            raise DatoInvalido("una semana empieza en lunes")
        self._lunes = lunes

    @classmethod
    def de(cls, fecha: date) -> "Semana":
        return cls(fecha - timedelta(days=fecha.weekday()))

    @property
    def lunes(self) -> date:
        return self._lunes

    @property
    def domingo(self) -> date:
        return self._lunes + timedelta(days=6)

    @property
    def inicio(self) -> datetime:
        return datetime.combine(self._lunes, time.min)

    @property
    def fin(self) -> datetime:
        return self.inicio + timedelta(days=7)

    def contiene(self, fecha: date) -> bool:
        return self._lunes <= fecha <= self.domingo

    def __eq__(self, otra: object) -> bool:
        if not isinstance(otra, Semana):
            return NotImplemented
        return self._lunes == otra._lunes

    def __hash__(self) -> int:
        return hash(self._lunes)

    def __repr__(self) -> str:
        return f"Semana({self._lunes.isoformat()})"


class Periodo:
    """Un mes calendario, unidad del cierre de pagos."""

    __slots__ = ("_anio", "_mes")

    def __init__(self, anio: int, mes: int) -> None:
        if not 1 <= mes <= 12:
            raise DatoInvalido("el mes va de 1 a 12")
        if anio < 2000:
            raise DatoInvalido("anio fuera de rango")
        self._anio = anio
        self._mes = mes

    @property
    def anio(self) -> int:
        return self._anio

    @property
    def mes(self) -> int:
        return self._mes

    @property
    def primer_dia(self) -> date:
        return date(self._anio, self._mes, 1)

    @property
    def primer_dia_siguiente(self) -> date:
        if self._mes == 12:
            return date(self._anio + 1, 1, 1)
        return date(self._anio, self._mes + 1, 1)

    @property
    def ultimo_dia(self) -> date:
        return self.primer_dia_siguiente - timedelta(days=1)

    def contiene(self, fecha: date) -> bool:
        return self.primer_dia <= fecha < self.primer_dia_siguiente

    def ya_termino(self, hoy: date) -> bool:
        return hoy >= self.primer_dia_siguiente

    def rango_de_semanas(self) -> tuple[datetime, datetime]:
        """Desde el lunes de la primera semana hasta el fin de la ultima.

        Hace falta porque el tope de horas es semanal y una semana puede
        quedar partida entre dos meses.
        """
        return Semana.de(self.primer_dia).inicio, Semana.de(self.ultimo_dia).fin

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Periodo):
            return NotImplemented
        return (self._anio, self._mes) == (otro._anio, otro._mes)

    def __hash__(self) -> int:
        return hash((self._anio, self._mes))

    def __str__(self) -> str:
        return f"{self._anio:04d}-{self._mes:02d}"
