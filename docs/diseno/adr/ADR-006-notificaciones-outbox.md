# ADR-006 Notificaciones con bandeja de salida (outbox)

- **Estado:** Aceptada
- **Fecha:** 2026-11-20

## Contexto
Muchas reglas terminan en "hay que avisarle a alguien": turno no cubierto, reservas canceladas, horas sin pagar. Si el correo falla, la operación de negocio no debe deshacerse ni perderse el aviso.

## Decisión
El adaptador del puerto `Notificador` inserta el aviso en la tabla `notificacion` dentro de la misma transacción de la operación. El trabajador la lee y envía por SMTP y Web Push, con reintentos.

## Consecuencias
- (+) Los avisos no se pierden y no bloquean la respuesta al usuario.
- (-) El aviso llega con unos segundos de retraso (aceptable, QA-13 pide menos de 5 minutos).
