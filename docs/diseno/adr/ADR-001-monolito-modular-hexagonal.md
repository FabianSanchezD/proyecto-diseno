# ADR-001 Monolito modular con arquitectura hexagonal

- **Estado:** Aceptada
- **Fecha:** 2026-11-16

## Contexto
Cuatro laboratorios, un equipo de tres personas, infraestructura propia del TEC y reglas de negocio densas (traslapes, topes, reservas, pago). Se necesita poder probar las reglas sin base de datos y cambiar adaptadores sin tocar el dominio.

## Decisión
Un monolito modular desplegado en varias réplicas, organizado en tres capas: dominio, aplicación (casos de uso y puertos) e infraestructura (adaptadores). Las dependencias apuntan solo hacia el dominio.

## Alternativas consideradas
- **Microservicios por módulo:** más contenedores, transacciones distribuidas entre horario y reservas (una reserva depende del turno). Demasiado costo operativo para el tamaño del problema.
- **Monolito en capas tradicional (MVC con modelo anémico):** las reglas terminarían en controladores y serían difíciles de probar.

## Consecuencias
- (+) Pruebas de dominio y casos de uso rápidas, con dobles.
- (+) Un solo despliegue y una sola base; transacciones locales.
- (-) Disciplina para no romper la regla de dependencias: se automatiza con una función de aptitud (ADR-009).
