# 1. Requerimientos, contexto y alcance

## 1.1 Contexto

La Escuela de Computación tiene cuatro laboratorios en dos campus (Cartago y San José). No los atiende personal administrativo: los cubren asistentes estudiantiles con beca que trabajan por turnos y cobran por hora. Hoy el horario vive en una hoja de cálculo, las postulaciones llegan por correo, los cambios de turno se acuerdan por mensajería y las máquinas se ocupan por orden de llegada.

De ahí salen cuatro problemas que se repiten cada semestre:

| Problema | Consecuencia | Qué lo resuelve en CompuLab |
|---|---|---|
| Turnos sin cubrir que nadie nota | El laboratorio abre tarde o no abre | Estado `NO_CUBIERTO` automático y aviso al coordinador; consulta semanal de turnos vacantes y no cubiertos |
| Cambios de turno no registrados | Las horas reportadas no son las trabajadas | Ofertas de cambio dentro del sistema con aprobación; pago calculado con marcas reales |
| Asistentes que pasan su tope | Becas rechaza el reporte un mes después | Regla de tope verificada al asignar y al aprobar cambios; horas excedentes registradas sin pago |
| Estudiantes sin máquina o con el laboratorio cerrado | Frustración, tiempo perdido | Reservas solo en franjas con turno; aviso si el turno se cae; liberación automática a los 15 minutos |

## 1.2 Actores

| Actor | Tipo | Responsabilidad |
|---|---|---|
| Coordinador de Soporte | Humano, principal | Abre la convocatoria, entrevista, admite con categoría y tope, da de baja, ve y modifica todos los horarios, cierra el mes, define tarifas |
| Coordinador de laboratorio | Humano, principal | Arma el horario de su laboratorio, aprueba o rechaza cambios de turno, consulta turnos sin cubrir |
| Asistente | Humano, principal | Marca entrada y salida, ofrece y toma turnos, marca máquinas fuera de servicio |
| Estudiante | Humano, principal | Reserva máquinas y las usa |
| Directorio institucional (Centro de Cómputo) | Sistema externo | Autentica y dice quién es quién |
| Oficina de Becas | Externo, no usa el sistema | Fija el tope semanal; recibe mensualmente el archivo de pago |
| Reloj (tarea programada) | Temporizador | Dispara vencimientos de ofertas, liberación de reservas, turnos no cubiertos y el cierre del día 1 |

## 1.3 Requerimientos funcionales

Prioridad: **N** núcleo ejecutable (implementado), **D** diseñado (no programado en esta entrega).

| Id | Requerimiento | Prioridad |
|---|---|---|
| RF-01 | Abrir una convocatoria por semestre | D |
| RF-02 | Postularse indicando bloques horarios disponibles y laboratorios de interés | D |
| RF-03 | Registrar entrevistas: quién la hizo, cuándo y con qué resultado | D |
| RF-04 | Admitir con categoría (A o B) y tope semanal, o rechazar; un rechazado puede volver a postularse | D |
| RF-05 | Corregir el tope semanal cuando Becas lo cambia | D |
| RF-06 | Registrar renuncia o baja; los turnos futuros quedan vacantes y se avisa | D |
| RF-07 | Asignar un turno respetando: sin traslapes (aunque sean otros laboratorios o campus), sin pasar el tope semanal y solo en bloques declarados salvo aceptación del asistente | **N** |
| RF-08 | Restringir el horario: el coordinador de laboratorio solo el suyo, Soporte todos | **N** |
| RF-09 | Ofrecer un turno a los asistentes del mismo laboratorio; el primero que lo toma queda pendiente de aprobación | D (dominio implementado) |
| RF-10 | Aprobar o rechazar un cambio; al aprobar se verifican otra vez traslape y tope | D (dominio implementado) |
| RF-11 | Vencer ofertas no tomadas 24 h antes del turno; retirar ofertas no tomadas | D (dominio implementado) |
| RF-12 | Marcar entrada y salida desde el celular en la puerta del laboratorio | D (dominio implementado) |
| RF-13 | Marcar como no cubierto un turno que terminó sin entrada y avisar al coordinador | D (dominio implementado) |
| RF-14 | Consultar por semana turnos sin asignar y turnos no cubiertos | D (pantalla) |
| RF-15 | Reservar una máquina con las reglas: franja abierta, máximo 2 h, una reserva activa, máximo 6 h por semana | **N** |
| RF-16 | Liberar la reserva si el estudiante no llega en 15 minutos | **N** (dominio) |
| RF-17 | Avisar a quien reservó si el turno de esa franja se cae | D |
| RF-18 | Marcar máquina fuera de servicio, cancelar reservas futuras y avisar; registrar reparación | D (dominio implementado) |
| RF-19 | Reporte por laboratorio y semana de máquinas fuera de servicio y uso de las demás | D |
| RF-20 | Cerrar el mes el día 1: horas reales, tarifa por categoría, recargo nocturno y de fin de semana, horas sobre el tope sin pagar y avisadas | **N** |
| RF-21 | Generar el archivo que acepta Becas | **N** |
| RF-22 | Un mes cerrado no se recalcula ni se corrige | **N** |
| RF-23 | Mantener tarifas y recargo como datos con vigencia | **N** |

## 1.4 Alcance

**Dentro:** reclutamiento, horario, cambios de turno, marcas, reservas, estado de máquinas, cierre mensual y cálculo de pago.

**Fuera (primera parte):**

- La asignación de becas y sus requisitos. El sistema recibe categoría y tope; no los calcula.
- El pago propiamente dicho: solo se calcula y se entrega el archivo.
- Inventario de hardware más allá de qué máquinas hay y si están en servicio.

## 1.5 Supuestos y decisiones de interpretación

1. La semana para el tope y la cuota de reservas va de lunes a domingo.
2. Un turno ocurre dentro de un solo día calendario.
3. El recargo aplica a todas las horas de un turno que **empieza** a las 18:00 o después, y a los turnos de sábado y domingo, según la hora programada de inicio.
4. Si un asistente trabaja más que su tope en una semana, las horas que se quedan sin pagar son las últimas en orden cronológico.
5. Una semana partida entre dos meses usa el tope de la semana completa; cada mes paga solo las horas de sus días.
6. Una marca de entrada sin salida no se paga: se registra como incidencia para resolver por fuera, porque no se sabe cuánto estuvo de verdad.
7. Para la cuota semanal de reservas cuentan las reservas finalizadas y las liberadas por no presentarse; no cuentan las canceladas por el sistema (máquina dañada o turno caído).
8. "Reserva activa" es una reserva en estado `ACTIVA` o `EN_USO` cuya franja todavía no termina.
9. Cada turno usa el tarifario vigente en su fecha, porque las tarifas cambian casi cada semestre.

## 1.6 Glosario

| Término | Definición |
|---|---|
| Turno | Laboratorio, día, hora de inicio, hora de fin y exactamente un responsable |
| Franja | Intervalo de tiempo semiabierto `[inicio, fin)` |
| Tope semanal | Máximo de horas por semana que Becas fija a un asistente |
| Bloque disponible | Día de la semana y rango de horas declarado en la postulación |
| Oferta de turno | Publicación de un turno que su responsable no puede cubrir |
| Marca | Hora real de entrada y salida de un asistente |
| Laboratorio abierto | Hay un turno vigente en curso |
| Tarifario | Tarifas por categoría y porcentaje de recargo vigentes desde una fecha |
| Cierre mensual | Resultado inmutable del cálculo de pago de un mes |
