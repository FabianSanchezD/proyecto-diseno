# ADR-003 PostgreSQL 14 con restricciones de exclusión como segunda barrera

- **Estado:** Aceptada
- **Fecha:** 2026-11-18

## Contexto
Dos coordinadores pueden asignar al mismo asistente al mismo tiempo, o dos estudiantes reservar la misma máquina. Las verificaciones en la aplicación tienen una ventana de carrera.

## Decisión
Además de las reglas en el dominio, la base garantiza con `EXCLUDE USING gist` (extensión `btree_gist`, disponible en PostgreSQL 14) que no existan dos turnos vigentes traslapados del mismo asistente ni dos reservas vigentes traslapadas de la misma máquina. El tope semanal y la cuota de reservas se verifican dentro de una transacción `SERIALIZABLE` con reintento.

## Alternativas consideradas
- **Solo validación en la aplicación:** deja la carrera abierta.
- **Bloqueo pesimista de tablas:** reduce concurrencia en finales de semestre.

## Consecuencias
- (+) Cero traslapes persistidos aunque falle una validación.
- (-) El adaptador traduce la violación `23P01` a `TraslapeDeTurno` o `MaquinaOcupada`.
