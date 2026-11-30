"""Turnos de asistente y sus marcas de entrada y salida."""

from __future__ import annotations

from datetime import datetime, time
from decimal import Decimal
from enum import Enum

from compulab.dominio.errores import DatoInvalido, EstadoInvalido, FranjaInvalida
from compulab.dominio.tiempo import Franja, horas_de

INICIO_HORARIO_NOCTURNO = time(18, 0)


class EstadoTurno(Enum):
    ASIGNADO = "asignado"
    OFRECIDO = "ofrecido"
    EN_CURSO = "en_curso"
    CUBIERTO = "cubierto"
    NO_CUBIERTO = "no_cubierto"
    VACANTE = "vacante"


# Estados en los que el turno compromete al asistente y mantiene el
# laboratorio abierto (o lo mantuvo, si ya ocurrio).
_ESTADOS_VIGENTES = frozenset(
    {
        EstadoTurno.ASIGNADO,
        EstadoTurno.OFRECIDO,
        EstadoTurno.EN_CURSO,
        EstadoTurno.CUBIERTO,
    }
)


class Marca:
    """Lo que el asistente estuvo de verdad, no lo que decia el horario."""

    __slots__ = ("_entrada", "_salida")

    def __init__(self, entrada: datetime, salida: datetime | None = None) -> None:
        if not isinstance(entrada, datetime):
            raise DatoInvalido("la entrada es una fecha y hora")
        if salida is not None and salida <= entrada:
            raise DatoInvalido("la salida debe ser posterior a la entrada")
        self._entrada = entrada
        self._salida = salida

    @property
    def entrada(self) -> datetime:
        return self._entrada

    @property
    def salida(self) -> datetime | None:
        return self._salida

    @property
    def esta_completa(self) -> bool:
        return self._salida is not None

    @property
    def horas(self) -> Decimal:
        if self._salida is None:
            return Decimal(0)
        return horas_de(self._salida - self._entrada)

    def con_salida(self, salida: datetime) -> "Marca":
        if self.esta_completa:
            raise EstadoInvalido("la salida ya estaba marcada")
        return Marca(self._entrada, salida)


class Turno:
    """Un laboratorio, un dia, una hora de inicio, una de fin y un responsable."""

    __slots__ = (
        "_id",
        "_laboratorio_id",
        "_franja",
        "_asistente_id",
        "_fuera_de_disponibilidad_aceptado",
        "_estado",
        "_marca",
    )

    def __init__(
        self,
        id: str,
        laboratorio_id: str,
        franja: Franja,
        asistente_id: str,
        fuera_de_disponibilidad_aceptado: bool = False,
        estado: EstadoTurno = EstadoTurno.ASIGNADO,
        marca: Marca | None = None,
    ) -> None:
        if not id or not id.strip():
            raise DatoInvalido("el turno necesita identificador")
        if not laboratorio_id or not laboratorio_id.strip():
            raise DatoInvalido("el turno pertenece a un laboratorio")
        if not isinstance(franja, Franja):
            raise DatoInvalido("el turno necesita una franja")
        if not franja.es_de_un_solo_dia():
            raise FranjaInvalida("un turno ocurre dentro de un solo dia")
        if not isinstance(estado, EstadoTurno):
            raise DatoInvalido("estado de turno desconocido")
        if estado is not EstadoTurno.VACANTE and not asistente_id:
            raise DatoInvalido("no existen turnos sin asistente responsable")
        if estado in (EstadoTurno.EN_CURSO, EstadoTurno.CUBIERTO) and marca is None:
            raise DatoInvalido("un turno en curso o cubierto tiene marca de entrada")
        self._id = id
        self._laboratorio_id = laboratorio_id
        self._franja = franja
        self._asistente_id = asistente_id if estado is not EstadoTurno.VACANTE else None
        self._fuera_de_disponibilidad_aceptado = fuera_de_disponibilidad_aceptado
        self._estado = estado
        self._marca = marca

    # Consultas

    @property
    def id(self) -> str:
        return self._id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def franja(self) -> Franja:
        return self._franja

    @property
    def asistente_id(self) -> str | None:
        return self._asistente_id

    @property
    def fuera_de_disponibilidad_aceptado(self) -> bool:
        return self._fuera_de_disponibilidad_aceptado

    @property
    def estado(self) -> EstadoTurno:
        return self._estado

    @property
    def marca(self) -> Marca | None:
        return self._marca

    @property
    def horas_programadas(self) -> Decimal:
        return self._franja.horas

    @property
    def horas_trabajadas(self) -> Decimal:
        return self._marca.horas if self._marca else Decimal(0)

    @property
    def tiene_marca_incompleta(self) -> bool:
        return self._marca is not None and not self._marca.esta_completa

    @property
    def esta_vigente(self) -> bool:
        """Compromete al asistente y mantiene abierto el laboratorio."""
        return self._estado in _ESTADOS_VIGENTES

    @property
    def es_nocturno(self) -> bool:
        return self._franja.inicio.time() >= INICIO_HORARIO_NOCTURNO

    @property
    def es_fin_de_semana(self) -> bool:
        return self._franja.inicio.weekday() >= 5

    @property
    def lleva_recargo(self) -> bool:
        return self.es_nocturno or self.es_fin_de_semana

    # Comandos

    def marcar_entrada(self, momento: datetime) -> None:
        if self._estado not in (EstadoTurno.ASIGNADO, EstadoTurno.OFRECIDO):
            raise EstadoInvalido("solo se marca entrada en un turno asignado")
        if momento >= self._franja.fin:
            raise EstadoInvalido("el turno ya termino")
        self._marca = Marca(momento)
        self._estado = EstadoTurno.EN_CURSO

    def marcar_salida(self, momento: datetime) -> None:
        if self._estado is not EstadoTurno.EN_CURSO or self._marca is None:
            raise EstadoInvalido("solo se marca salida en un turno en curso")
        self._marca = self._marca.con_salida(momento)
        self._estado = EstadoTurno.CUBIERTO

    def cerrar_si_no_se_cubrio(self, ahora: datetime) -> bool:
        """Si el turno termino sin entrada, queda como no cubierto."""
        if ahora >= self._franja.fin and self._estado in (
            EstadoTurno.ASIGNADO,
            EstadoTurno.OFRECIDO,
        ):
            self._estado = EstadoTurno.NO_CUBIERTO
            return True
        return False

    def ofrecer(self) -> None:
        if self._estado is not EstadoTurno.ASIGNADO:
            raise EstadoInvalido("solo se ofrece un turno asignado")
        self._estado = EstadoTurno.OFRECIDO

    def retirar_oferta(self) -> None:
        if self._estado is not EstadoTurno.OFRECIDO:
            raise EstadoInvalido("el turno no estaba ofrecido")
        self._estado = EstadoTurno.ASIGNADO

    def transferir_a(self, asistente_id: str) -> None:
        if self._estado is not EstadoTurno.OFRECIDO:
            raise EstadoInvalido("solo se transfiere un turno ofrecido")
        if not asistente_id:
            raise DatoInvalido("el turno necesita un nuevo responsable")
        self._asistente_id = asistente_id
        self._fuera_de_disponibilidad_aceptado = False
        self._estado = EstadoTurno.ASIGNADO

    def quedar_vacante(self) -> None:
        """El responsable renuncio o fue dado de baja antes del turno."""
        if self._estado not in (EstadoTurno.ASIGNADO, EstadoTurno.OFRECIDO):
            raise EstadoInvalido("solo un turno futuro puede quedar vacante")
        self._asistente_id = None
        self._estado = EstadoTurno.VACANTE

    def reasignar(self, asistente_id: str) -> None:
        if self._estado is not EstadoTurno.VACANTE:
            raise EstadoInvalido("solo se reasigna un turno vacante")
        if not asistente_id:
            raise DatoInvalido("el turno necesita un responsable")
        self._asistente_id = asistente_id
        self._estado = EstadoTurno.ASIGNADO
