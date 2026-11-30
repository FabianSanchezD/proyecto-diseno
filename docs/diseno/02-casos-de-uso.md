# 2. Casos de uso

## 2.1 Diagrama general

```mermaid
flowchart LR
    soporte([Coordinador de Soporte])
    coord([Coordinador de laboratorio])
    asistente([Asistente])
    estudiante([Estudiante])
    reloj([Reloj programado])
    directorio[[Directorio institucional]]
    becas[[Oficina de Becas]]

    subgraph CompuLab
        cu1((CU-01 Asignar turno))
        cu2((CU-02 Reservar máquina))
        cu3((CU-03 Cerrar mes))
        cu4((CU-04 Abrir convocatoria))
        cu5((CU-05 Postularse))
        cu6((CU-06 Entrevistar y decidir))
        cu7((CU-07 Dar de baja o renunciar))
        cu8((CU-08 Ofrecer turno))
        cu9((CU-09 Tomar oferta))
        cu10((CU-10 Aprobar cambio))
        cu11((CU-11 Marcar entrada y salida))
        cu12((CU-12 Marcar máquina fuera de servicio))
        cu13((CU-13 Consultar turnos sin cubrir))
        cu14((CU-14 Reporte de uso de máquinas))
        cu15((CU-15 Definir tarifas))
        cu16((CU-16 Procesos automáticos))
    end

    soporte --- cu1 & cu3 & cu4 & cu6 & cu7 & cu13 & cu14 & cu15
    coord --- cu1 & cu10 & cu13
    asistente --- cu7 & cu8 & cu9 & cu11 & cu12
    estudiante --- cu2 & cu5
    reloj --- cu3 & cu16
    cu3 --- becas
    cu2 -.autentica.- directorio
```

Los casos CU-01, CU-02 y CU-03 se implementan de punta a punta. El resto se diseña.

## 2.2 CU-01 Asignar turno

| Campo | Contenido |
|---|---|
| Actor principal | Coordinador de laboratorio (o Coordinador de Soporte) |
| Objetivo | Dejar un turno con exactamente un responsable sin violar las tres reglas |
| Precondiciones | El solicitante está autenticado; el laboratorio y el asistente existen |
| Disparador | El coordinador elige asistente, día y horas en el horario |

**Escenario principal**

1. El coordinador indica laboratorio, asistente, inicio y fin.
2. El sistema verifica que el coordinador puede gestionar ese laboratorio.
3. El sistema valida la franja (fin posterior al inicio, un solo día).
4. El sistema verifica que la franja es futura.
5. El sistema verifica que el asistente está activo.
6. El sistema verifica que no hay traslape con otro turno del asistente, en cualquier laboratorio o campus.
7. El sistema verifica que las horas de la semana más el turno no pasan el tope.
8. El sistema verifica que el bloque está en la disponibilidad declarada.
9. El sistema crea el turno en estado `ASIGNADO`, lo guarda y notifica al asistente.

**Extensiones**

| Id | Condición | Resultado |
|---|---|---|
| E1 | 2a. El coordinador no gestiona ese laboratorio | `PermisoDenegado`; no se crea nada |
| E2 | 3a. Fin antes del inicio o cruza la medianoche | `FranjaInvalida` |
| E3 | 4a. La franja ya empezó | `FranjaEnElPasado` |
| E4 | 5a. Asistente que renunció o fue dado de baja | `AsistenteInactivo` |
| E5 | 6a. Traslape, incluso con otro laboratorio u otro campus | `TraslapeDeTurno` |
| E6 | 7a. Se pasaría del tope semanal | `TopeSemanalExcedido` |
| E7 | 8a. Bloque no declarado y el asistente no lo aceptó | `FueraDeDisponibilidad` |
| E8 | 8b. Bloque no declarado y el asistente lo aceptó | Se asigna y queda registrada la aceptación |

**Contrato de la operación** `AsignarTurno.ejecutar(solicitud)`

- *Precondiciones:* solicitante, laboratorio y asistente existen.
- *Poscondiciones:*
  - **P1** Se creó un `Turno` nuevo asociado al laboratorio, la franja y el asistente pedidos.
  - **P2** El turno quedó en estado `ASIGNADO`.
  - **P3** Las horas asignadas del asistente en esa semana aumentaron en la duración del turno y no superan su tope.
  - **P4** El turno registra si se asignó fuera de la disponibilidad declarada con aceptación del asistente.
  - **P5** Se notificó al asistente.

## 2.3 CU-02 Reservar máquina

| Campo | Contenido |
|---|---|
| Actor principal | Estudiante de la Escuela |
| Objetivo | Asegurar una máquina en una franja en que el laboratorio estará abierto |
| Precondiciones | El estudiante entró con su cuenta institucional |
| Disparador | El estudiante elige laboratorio, día, hora, duración y máquina |

**Escenario principal**

1. El estudiante elige máquina y franja.
2. El sistema confirma con el directorio que es estudiante de la Escuela.
3. El sistema verifica que la duración no pasa de 2 horas.
4. El sistema verifica que la franja es futura.
5. El sistema verifica que hay turnos vigentes que cubren la franja completa, sin huecos.
6. El sistema verifica que la máquina está en servicio.
7. El sistema verifica que la máquina no está reservada en esa franja.
8. El sistema verifica que el estudiante no tiene otra reserva activa.
9. El sistema verifica que con esta reserva no pasa de 6 h en la semana.
10. El sistema crea la reserva en estado `ACTIVA` con plazo de presentación a los 15 minutos, la guarda y confirma al estudiante.

**Extensiones**

| Id | Condición | Resultado |
|---|---|---|
| E1 | 2a. No es estudiante de la Escuela | `PermisoDenegado` |
| E2 | 3a. Más de 2 horas | `DuracionExcedida` |
| E3 | 4a. Franja ya empezada | `FranjaEnElPasado` |
| E4 | 5a. Sin turno que cubra toda la franja (incluye turnos no cubiertos) | `LaboratorioCerrado` |
| E5 | 6a. Máquina fuera de servicio | `MaquinaFueraDeServicio` |
| E6 | 7a. Máquina ya reservada | `MaquinaOcupada` |
| E7 | 8a. Ya tiene una reserva activa | `ReservaActivaExistente` |
| E8 | 9a. Pasaría de 6 h en la semana | `CuotaSemanalExcedida` |

**Contrato de la operación** `ReservarMaquina.ejecutar(solicitud)`

- *Precondiciones:* la máquina existe.
- *Poscondiciones:*
  - **P1** Se creó una `Reserva` en estado `ACTIVA` para el estudiante, la máquina y la franja.
  - **P2** La máquina quedó ocupada en esa franja: otra reserva traslapada se rechaza.
  - **P3** La reserva tiene plazo de presentación igual al inicio más 15 minutos; vencido sin llegada, se libera y la máquina vuelve a estar disponible.
  - **P4** Las horas reservadas del estudiante en la semana aumentaron en la duración (sin pasar de 6).
  - **P5** Se notificó la confirmación al estudiante, con la hora límite de llegada.

## 2.4 CU-03 Cerrar mes

| Campo | Contenido |
|---|---|
| Actor principal | Reloj programado (día 1, 02:00); el Coordinador de Soporte puede dispararlo a mano |
| Objetivo | Calcular el pago del mes anterior y entregar el archivo a Becas |
| Precondiciones | Existe al menos un tarifario |
| Disparador | Primer día del mes |

**Escenario principal**

1. El sistema verifica que el mes terminó.
2. El sistema verifica que el mes no se cerró antes.
3. El sistema obtiene los turnos de todas las semanas que tocan el mes.
4. Por asistente, en orden cronológico, suma las horas reales de sus marcas y separa por semana lo que cabe en el tope.
5. Para cada turno del mes aplica la tarifa vigente en su fecha, con recargo si empieza a las 18:00 o después, o si es sábado o domingo.
6. Registra las horas sobre el tope como no pagadas.
7. Crea el `CierreMensual` inmutable, genera el archivo para Becas y lo guarda.
8. Si hubo horas sin pagar o incidencias, notifica al Coordinador de Soporte.

**Extensiones**

| Id | Condición | Resultado |
|---|---|---|
| E1 | 1a. El mes no ha terminado | `MesNoTerminado`; no se guarda nada |
| E2 | 2a. Ya estaba cerrado | `MesYaCerrado`; no se recalcula ni se exporta |
| E3 | 5a. No hay tarifario vigente para una fecha | `TarifarioNoDefinido`; no se cierra |
| E4 | 4a. Turno con entrada y sin salida | No se paga; se registra incidencia |
| E5 | 4b. Turno no cubierto (sin entrada) | No genera horas ni línea |
| E6 | 4c. Semana partida entre dos meses | El tope usa la semana completa; se paga solo lo del mes |
| E7 | 5b. Las tarifas cambiaron a mitad de mes | Cada turno usa la tarifa vigente en su fecha |

**Contrato de la operación** `CerrarMes.ejecutar(anio, mes)`

- *Precondiciones:* el periodo es válido.
- *Poscondiciones:*
  - **P1** Existe un `CierreMensual` registrado e inmutable para el periodo.
  - **P2** Hay una línea de pago por cada asistente con horas en el mes, calculadas con sus marcas reales.
  - **P3** Las horas de turnos nocturnos o de fin de semana se pagan con recargo; el resto, con la tarifa base de su categoría.
  - **P4** Las horas sobre el tope semanal quedan registradas como no pagadas y no suman al monto.
  - **P5** Se generó el archivo para Becas con una fila por línea de pago.
  - **P6** Si hubo horas sin pagar o incidencias, se notificó al Coordinador de Soporte.

## 2.5 Casos de uso diseñados (resumen)

| Id | Nombre | Actor | Escenario resumido | Reglas clave |
|---|---|---|---|---|
| CU-04 | Abrir convocatoria | Soporte | Define semestre y fechas; queda abierta para postulaciones | Una convocatoria abierta por semestre |
| CU-05 | Postularse | Estudiante | Indica bloques y laboratorios | Un rechazado puede postularse el semestre siguiente |
| CU-06 | Entrevistar y decidir | Soporte | Registra entrevista (quién, cuándo, resultado); admite con categoría y tope o rechaza | Admitir exige categoría y tope |
| CU-07 | Dar de baja o renunciar | Soporte o asistente | Cambia estado; turnos futuros pasan a `VACANTE` y se avisa al coordinador | Inactivo no recibe turnos |
| CU-08 | Ofrecer turno | Asistente | Publica su turno a los del mismo laboratorio | Solo más de 24 h antes; se puede retirar si nadie lo tomó |
| CU-09 | Tomar oferta | Asistente | El primero que la toma queda pendiente | No se toma la propia ni una vencida |
| CU-10 | Aprobar cambio | Coordinador de laboratorio | Aprueba (revalida traslape y tope) o rechaza sin razón | Si falla una regla no se puede aprobar |
| CU-11 | Marcar entrada y salida | Asistente | Desde el celular, en la puerta; abre o cierra el laboratorio | Se paga lo real |
| CU-12 | Marcar máquina fuera de servicio | Asistente | Cancela reservas futuras y avisa; luego registra reparación | Solo el asistente de turno o el coordinador |
| CU-13 | Consultar turnos sin cubrir | Coordinadores | Lista por semana vacantes y no cubiertos | Coordinador de laboratorio solo el suyo |
| CU-14 | Reporte de uso de máquinas | Soporte | Por laboratorio y semana: fuera de servicio y horas de uso | Para justificar presupuesto |
| CU-15 | Definir tarifas | Soporte | Registra nuevo tarifario con fecha de vigencia | No se edita uno usado en un cierre |
| CU-16 | Procesos automáticos | Reloj | Vence ofertas, libera reservas, marca turnos no cubiertos, cancela reservas de turnos caídos | Idempotentes |
