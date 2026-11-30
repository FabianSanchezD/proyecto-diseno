# ADR-008 Front end con Next.js, React y Tailwind CSS, instalable como PWA

- **Estado:** Aceptada (reemplaza la versión inicial con HTML y JavaScript sin framework)
- **Fecha:** 2026-11-30

## Contexto
Los asistentes marcan entrada de pie en la puerta con el celular; los estudiantes reservan desde el teléfono; los coordinadores arman horarios en computadora. No hay presupuesto para tiendas de aplicaciones ni licencias. Las pantallas tienen bastante estado (propuesta de turno, verificación en vivo, flujo de reserva en pasos, confirmación de cierre) y comparten componentes visuales.

## Decisión
Una sola aplicación web responsiva, diseñada primero para el celular e instalable como PWA, construida con:

- **Next.js 16 (App Router)** con **React 19** y **TypeScript**: una ruta por pantalla (`/`, `/horario`, `/reservas`, `/cierre`). Las páginas son componentes de servidor que se prerenderizan estáticamente; solo las partes interactivas son componentes de cliente (`"use client"`).
- **Tailwind CSS 4**: los tokens de diseño (colores y sombras) se definen una vez en `@theme` y Tailwind genera utilidades con nombre de negocio (`bg-primario`, `text-alerta`).
- Las reglas se reflejan en el cliente (`lib/reglas.ts`) solo para dar retroalimentación inmediata; la validación que vale es la del servidor.

Todo es código abierto (licencia MIT) y corre en un contenedor Node.js en la infraestructura del TEC.

## Alternativas consideradas
- **HTML, CSS y JavaScript sin framework:** cero dependencias, pero el estado de cada pantalla se manejaba a mano manipulando el DOM y los componentes visuales se duplicaban.
- **Aplicación nativa:** costo de publicación y mantenimiento en dos plataformas.
- **Vue o Svelte:** viables; se eligió React por la experiencia del equipo y por el ecosistema de Next.js.

## Consecuencias
- (+) Componentes reutilizables y tipados; el estado de cada caso de uso vive en un componente contenedor.
- (+) Páginas prerenderizadas: carga rápida en las redes del campus.
- (+) Tailwind mantiene la consistencia visual sin hojas de estilo que crezcan sin control.
- (-) Requiere Node.js en el build y un contenedor más que operar.
- (-) Las reglas existen en dos lugares; se mitiga con las pruebas del servidor como fuente de verdad.
