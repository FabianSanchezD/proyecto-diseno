"""Usuarios y roles del sistema.

La identidad la confirma el directorio institucional; aqui solo se modela
que puede hacer cada rol.
"""

from __future__ import annotations

from enum import Enum

from compulab.dominio.errores import DatoInvalido


class Rol(Enum):
    COORDINADOR_SOPORTE = "coordinador_soporte"
    COORDINADOR_LABORATORIO = "coordinador_laboratorio"
    ASISTENTE = "asistente"
    ESTUDIANTE = "estudiante"


class Usuario:
    __slots__ = ("_id", "_nombre", "_rol", "_laboratorio_id")

    def __init__(
        self, id: str, nombre: str, rol: Rol, laboratorio_id: str | None = None
    ) -> None:
        if not id or not id.strip():
            raise DatoInvalido("el usuario necesita identificador")
        if not nombre or not nombre.strip():
            raise DatoInvalido("el usuario necesita nombre")
        if not isinstance(rol, Rol):
            raise DatoInvalido("rol desconocido")
        if rol is Rol.COORDINADOR_LABORATORIO and not laboratorio_id:
            raise DatoInvalido("un coordinador de laboratorio coordina un laboratorio")
        if rol is Rol.COORDINADOR_SOPORTE and laboratorio_id:
            raise DatoInvalido("el coordinador de soporte no se limita a un laboratorio")
        self._id = id
        self._nombre = nombre
        self._rol = rol
        self._laboratorio_id = laboratorio_id

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def rol(self) -> Rol:
        return self._rol

    @property
    def laboratorio_id(self) -> str | None:
        return self._laboratorio_id

    def puede_gestionar_horario(self, laboratorio_id: str) -> bool:
        """Soporte gestiona todos; un coordinador de laboratorio, solo el suyo."""
        if self._rol is Rol.COORDINADOR_SOPORTE:
            return True
        if self._rol is Rol.COORDINADOR_LABORATORIO:
            return self._laboratorio_id == laboratorio_id
        return False
