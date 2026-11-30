# ADR-002 Python 3.12 y FastAPI para el servidor

- **Estado:** Aceptada
- **Fecha:** 2026-11-16

## Contexto
Todo debe ser código abierto y correr en contenedores Linux. El equipo domina Python. Las reglas de negocio se expresan mejor con tipos y `Decimal` para dinero.

## Decisión
Python 3.12 con FastAPI para la API, `typing.Protocol` para los puertos, `decimal.Decimal` para horas y montos, pytest para las pruebas.

## Alternativas consideradas
- **Java con Spring Boot:** robusto, pero más ceremonia y mayor consumo de memoria por réplica.
- **Node.js con NestJS:** buen rendimiento de E/S, pero la aritmética decimal requiere bibliotecas externas.

## Consecuencias
- (+) Dominio sin dependencias externas; `Protocol` permite inyección sin herencia.
- (+) FastAPI genera OpenAPI y valida entradas.
- (-) Rendimiento por núcleo menor que en JVM; se mitiga con réplicas y consultas acotadas.
