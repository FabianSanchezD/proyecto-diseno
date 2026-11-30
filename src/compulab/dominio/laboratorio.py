"""Laboratorios y maquinas."""

from __future__ import annotations

from enum import Enum
from typing import Iterable

from compulab.dominio.errores import DatoInvalido, EstadoInvalido


class EstadoMaquina(Enum):
    EN_SERVICIO = "en_servicio"
    FUERA_DE_SERVICIO = "fuera_de_servicio"


class Maquina:
    __slots__ = ("_id", "_laboratorio_id", "_estado")

    def __init__(
        self,
        id: str,
        laboratorio_id: str,
        estado: EstadoMaquina = EstadoMaquina.EN_SERVICIO,
    ) -> None:
        if not id or not id.strip():
            raise DatoInvalido("la maquina necesita identificador")
        if not laboratorio_id or not laboratorio_id.strip():
            raise DatoInvalido("la maquina pertenece a un laboratorio")
        if not isinstance(estado, EstadoMaquina):
            raise DatoInvalido("estado de maquina desconocido")
        self._id = id
        self._laboratorio_id = laboratorio_id
        self._estado = estado

    @property
    def id(self) -> str:
        return self._id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def estado(self) -> EstadoMaquina:
        return self._estado

    @property
    def en_servicio(self) -> bool:
        return self._estado is EstadoMaquina.EN_SERVICIO

    def marcar_fuera_de_servicio(self) -> None:
        if not self.en_servicio:
            raise EstadoInvalido("la maquina ya estaba fuera de servicio")
        self._estado = EstadoMaquina.FUERA_DE_SERVICIO

    def marcar_reparada(self) -> None:
        if self.en_servicio:
            raise EstadoInvalido("la maquina ya estaba en servicio")
        self._estado = EstadoMaquina.EN_SERVICIO


class Laboratorio:
    """Un laboratorio tiene un numero fijo de maquinas identificadas."""

    __slots__ = ("_id", "_nombre", "_campus", "_maquinas")

    def __init__(
        self, id: str, nombre: str, campus: str, maquinas: Iterable[str]
    ) -> None:
        if not id or not id.strip():
            raise DatoInvalido("el laboratorio necesita identificador")
        if not nombre or not nombre.strip():
            raise DatoInvalido("el laboratorio necesita nombre")
        if not campus or not campus.strip():
            raise DatoInvalido("el laboratorio esta en un campus")
        ids = tuple(maquinas)
        if not ids:
            raise DatoInvalido("un laboratorio tiene al menos una maquina")
        if len(set(ids)) != len(ids):
            raise DatoInvalido("los identificadores de maquina no se repiten")
        self._id = id
        self._nombre = nombre
        self._campus = campus
        self._maquinas = ids

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def campus(self) -> str:
        return self._campus

    @property
    def maquinas(self) -> tuple[str, ...]:
        return self._maquinas

    @property
    def cantidad_de_maquinas(self) -> int:
        return len(self._maquinas)

    def tiene_maquina(self, maquina_id: str) -> bool:
        return maquina_id in self._maquinas
