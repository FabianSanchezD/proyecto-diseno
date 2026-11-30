# ADR-009 Funciones de aptitud en el build

- **Estado:** Aceptada
- **Fecha:** 2026-11-24

## Contexto
La arquitectura hexagonal solo sirve si se respeta. Una importación descuidada del dominio hacia la infraestructura, o un `datetime.now()` dentro de una regla, rompe la testabilidad sin que nadie lo note.

## Decisión
Dos funciones de aptitud en `aptitud/reglas.py`, ejecutadas por `python -m aptitud` en el CI antes de las pruebas:

1. **Regla de dependencias entre capas:** analiza el árbol sintáctico de cada módulo y falla si el dominio importa aplicación o infraestructura, o si la aplicación importa infraestructura (incluye importaciones relativas).
2. **Dominio sin entrada y salida:** falla si el dominio importa módulos de red, archivos, procesos, base de datos o tiempo del sistema, o si llama a `now()`, `today()`, `utcnow()`, `open()`, `print()` o `input()`.

Cada una tiene una prueba que le planta una violación en un paquete temporal y exige que la encuentre.

## Consecuencias
- (+) La arquitectura deja de depender de la memoria del equipo.
- (-) Falsos positivos posibles si alguien llama `now` a un método propio del dominio; se renombra.
