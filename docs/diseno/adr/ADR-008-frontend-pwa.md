# ADR-008 Front end web responsivo e instalable (PWA) sin framework

- **Estado:** Aceptada
- **Fecha:** 2026-11-22

## Contexto
Los asistentes marcan entrada de pie en la puerta con el celular; los estudiantes reservan desde el teléfono; los coordinadores arman horarios en computadora. No hay presupuesto para tiendas de aplicaciones ni licencias.

## Decisión
Una sola aplicación web responsiva, diseñada primero para el celular e instalable como PWA. Para el núcleo se usa HTML, CSS y JavaScript sin framework ni paso de compilación, lo que simplifica servirla desde Nginx y revisarla. Las reglas se reflejan en el cliente solo para dar retroalimentación inmediata; la validación que vale es la del servidor.

## Alternativas consideradas
- **Aplicación nativa:** costo de publicación y mantenimiento en dos plataformas.
- **React o Vue:** razonable si el front crece; se puede migrar por pantalla.

## Consecuencias
- (+) Cero dependencias y carga rápida en redes del campus.
- (-) Las reglas existen en dos lugares; se mitiga con pruebas del servidor como fuente de verdad.
