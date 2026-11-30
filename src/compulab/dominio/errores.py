"""Errores del dominio.

Cada regla de negocio que el sistema no puede dejar pasar tiene su propio
tipo de error, para que la capa de aplicacion y las pruebas puedan
distinguir con precision cual regla se violo.
"""


class ErrorDeDominio(Exception):
    """Base de todos los errores de reglas de negocio."""


# Generales
class DatoInvalido(ErrorDeDominio):
    """Un valor no cumple la invariante de la clase que lo recibe."""


class FranjaInvalida(ErrorDeDominio):
    """Una franja de tiempo no tiene sentido (fin antes del inicio, etc.)."""


class FranjaEnElPasado(ErrorDeDominio):
    """Se intento programar algo que ya empezo o ya ocurrio."""


class EstadoInvalido(ErrorDeDominio):
    """La transicion de estado pedida no esta permitida."""


class PermisoDenegado(ErrorDeDominio):
    """El usuario no tiene autoridad para la operacion."""


class RecursoNoEncontrado(ErrorDeDominio):
    """El recurso pedido no existe."""


# Horario
class AsistenteInactivo(ErrorDeDominio):
    """A un asistente que ya no esta activo no se le asignan turnos."""


class TraslapeDeTurno(ErrorDeDominio):
    """El asistente ya tiene un turno que choca con la franja."""


class TopeSemanalExcedido(ErrorDeDominio):
    """La asignacion haria que el asistente pase su tope semanal."""


class FueraDeDisponibilidad(ErrorDeDominio):
    """El bloque no fue declarado disponible y el asistente no lo acepto."""


class OfertaNoDisponible(ErrorDeDominio):
    """La oferta de cambio ya no se puede tomar, retirar ni aprobar."""


# Reservas
class DuracionExcedida(ErrorDeDominio):
    """Una reserva no puede pasar de dos horas."""


class LaboratorioCerrado(ErrorDeDominio):
    """No hay turno de asistente que cubra toda la franja pedida."""


class MaquinaFueraDeServicio(ErrorDeDominio):
    """La maquina esta danada."""


class MaquinaOcupada(ErrorDeDominio):
    """La maquina ya esta reservada en esa franja."""


class ReservaActivaExistente(ErrorDeDominio):
    """El estudiante ya tiene otra reserva activa."""


class CuotaSemanalExcedida(ErrorDeDominio):
    """El estudiante pasaria de seis horas reservadas en la semana."""


# Cierre de mes
class MesNoTerminado(ErrorDeDominio):
    """No se puede cerrar un mes que todavia no termina."""


class MesYaCerrado(ErrorDeDominio):
    """Un mes cerrado no se vuelve a calcular."""


class TarifarioNoDefinido(ErrorDeDominio):
    """No hay tarifas vigentes para la fecha pedida."""
