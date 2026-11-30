# 11. Descripción y justificación del diseño UX/UI

Las pantallas están en [`frontend/`](../../frontend/) y se abren directamente en el navegador. Usan datos de demostración y no se conectan a la base de datos.

## 11.1 Usuarios y contexto de uso

| Usuario | Dispositivo y contexto | Lo que más le importa |
|---|---|---|
| Coordinador de laboratorio | Computadora, al inicio del semestre y en el día a día | Armar el horario rápido sin violar reglas; ver qué está sin cubrir |
| Coordinador de Soporte | Computadora | Visión de los cuatro laboratorios; cierre de mes sin errores |
| Asistente | Celular, de pie en la puerta del laboratorio | Marcar entrada con un toque |
| Estudiante | Celular, a veces caminando hacia el laboratorio | Saber si hay máquina y si el laboratorio estará abierto |

## 11.2 Pantallas

| Pantalla | Caso de uso | Decisiones principales |
|---|---|---|
| `index.html` Panel | Visión general | Lo urgente primero: estado abierto o cerrado de cada laboratorio, turnos sin responsable y máquinas dañadas; accesos a las tareas frecuentes; marca de entrada en un diálogo de un toque |
| `horario.html` Horario | CU-01 | Rejilla semanal con la propuesta dibujada en vivo; lista de verificación de las reglas que se actualiza con cada cambio; botón deshabilitado con el motivo explicado |
| `reservas.html` Reservar | CU-02 | Diseño móvil en tres pasos (dónde, cuándo, máquina); estado del laboratorio en la franja; máquinas con estado escrito, no solo por color; confirmación con hora límite de llegada |
| `cierre.html` Cierre | CU-03 | Vista previa antes de cerrar; alertas de horas sin pagar e incidencias arriba de la tabla; confirmación explícita porque es irreversible; descarga del archivo para Becas |

## 11.3 Heurísticas de Nielsen aplicadas

| Heurística | Cómo se aplica |
|---|---|
| 1. Visibilidad del estado del sistema | Insignias Abierto o Cerrado por laboratorio; barra de horas contra el tope; barra de cuota semanal de reservas; estado del periodo (Pendiente o Cerrado) |
| 2. Correspondencia con el mundo real | Lenguaje de la Escuela: turno, tope, Becas, carné; días y horas como los dice la gente ("Hoy", "9:15") |
| 3. Control y libertad | "Deshacer" tras asignar un turno; "Cancelar reserva" en la confirmación; "Volver" en el diálogo de cierre |
| 4. Consistencia y estándares | Mismos colores para el mismo significado en todas las pantallas (verde correcto, ámbar atención, rojo error); misma barra de navegación |
| 5. Prevención de errores | Las reglas se verifican antes de enviar: el botón de asignar se deshabilita y las máquinas ocupadas o dañadas no se pueden elegir; la duración de reserva no ofrece más de 2 h; el cierre pide confirmar que se revisó |
| 6. Reconocer antes que recordar | El selector de asistente muestra sus horas usadas y su tope; hacer clic en una celda de la rejilla llena día y hora |
| 7. Flexibilidad y eficiencia | Clic directo en la rejilla para expertos; formulario completo para quien prefiere campos |
| 8. Diseño estético y minimalista | Una tarea por pantalla; información secundaria en texto de ayuda |
| 9. Ayudar a reconocer y recuperarse de errores | Mensajes que dicen qué regla falla y por qué ("Choca con su turno en Laboratorio 3, San José, 8:00 a 11:00"), y qué hacer ("Elegí una duración menor") |
| 10. Ayuda y documentación | Textos de ayuda junto a los campos: "Solo puede armar el horario de su laboratorio" |

## 11.4 Principios de diseño visual

- **Jerarquía:** título, subtítulo de contexto y luego contenido; las alertas van antes de las tablas.
- **Ley de Fitts:** botones y objetivos táctiles de al menos 44 px de alto; el botón principal de reserva ocupa todo el ancho en el celular.
- **Ley de Hick:** pocas opciones por paso (chips de laboratorio y día; cuatro duraciones).
- **Proximidad y región común (Gestalt):** cada paso del flujo de reserva en su propio bloque numerado; tarjetas para agrupar.
- **Color con significado y redundancia:** el estado nunca se comunica solo con color; siempre hay texto ("Libre", "Ocupada", "Dañada", ✓ y ✕).
- **Tokens de diseño:** colores, radios y sombras definidos como variables CSS en `:root` para mantener consistencia.

## 11.5 Accesibilidad (WCAG 2.1 AA)

- Contraste de texto mayor o igual a 4,5:1 sobre fondos claros.
- Enlace "Saltar al contenido" y foco visible de alto contraste.
- `aria-live` en la lista de verificaciones, el estado del laboratorio y las notificaciones emergentes.
- `role="progressbar"` con valores para el tope y la cuota.
- Etiquetas `label` asociadas a todos los campos; `aria-pressed` en chips y máquinas.
- `dialog` nativo para confirmaciones, con manejo de foco del navegador.
- Tablas con `caption`, encabezados `th` y alineación numérica tabular.

## 11.6 Diseño responsivo

Mobile first: una columna por defecto y rejillas de dos, cuatro o lateral a partir de 720 px. La rejilla semanal se desplaza horizontalmente en pantallas angostas en lugar de comprimirse hasta ser ilegible.

## 11.7 Retroalimentación en el cliente y validación en el servidor

`frontend/js/reglas.js` replica las reglas para responder al instante, pero la validación que vale es la del dominio en el servidor (ADR-008). Si el servidor rechaza algo que el cliente aceptó (por ejemplo, otro coordinador asignó primero), la pantalla muestra el mensaje del servidor y recarga el horario.
