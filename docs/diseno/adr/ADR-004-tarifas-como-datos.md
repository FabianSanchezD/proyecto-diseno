# ADR-004 Tarifas y recargo como datos versionados por vigencia

- **Estado:** Aceptada
- **Fecha:** 2026-11-18

## Contexto
Soporte cambia tarifas y recargo casi cada semestre y casi nunca con tiempo. Un cierre puede abarcar turnos con tarifas distintas.

## Decisión
Las tarifas viven en la tabla `tarifario` con fecha `vigente_desde`. El dominio modela `Tarifario` y `CatalogoDeTarifas.vigente_en(fecha)`; cada turno se paga con la tarifa vigente en su fecha. Un tarifario usado por un cierre no se modifica: se registra uno nuevo. El caso de uso lo obtiene por el puerto `ProveedorDeTarifas` (patrón Estrategia).

## Alternativas consideradas
- **Constantes en el código o variables de entorno:** cada cambio exige despliegue y pierde la historia.

## Consecuencias
- (+) Cambiar tarifas toma minutos y no requiere desarrolladores.
- (+) Un cierre se puede explicar después con la tarifa exacta que usó.
- (-) Si no hay tarifario para una fecha el cierre se detiene (`TarifarioNoDefinido`), lo cual es preferible a pagar mal.
