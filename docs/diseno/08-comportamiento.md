# 8. Comportamiento

## 8.1 Secuencia CU-01 Asignar turno

```mermaid
sequenceDiagram
    actor C as Coordinador
    participant API as API FastAPI
    participant CU as AsignarTurno
    participant U as RepositorioUsuarios
    participant A as RepositorioAsistentes
    participant T as RepositorioTurnos
    participant R as ReglasDeAsignacion
    participant N as Notificador

    C->>API: POST /laboratorios/L1/turnos
    API->>CU: ejecutar(solicitud)
    CU->>U: obtener(solicitante)
    alt no gestiona el laboratorio
        CU-->>API: PermisoDenegado
    end
    CU->>CU: Franja(inicio, fin), futura y de un día
    CU->>A: obtener(asistente)
    CU->>T: de_asistente(id, semana)
    CU->>R: verificar_asignacion(asistente, franja, turnos, acepta)
    R->>R: activo, traslape, tope, disponibilidad
    alt alguna regla falla
        R-->>CU: error de dominio
        CU-->>API: 409 con la regla violada
    else todo bien
        R-->>CU: fuera_de_disponibilidad
        CU->>T: guardar(Turno ASIGNADO)
        CU->>N: notificar(asistente)
        CU-->>API: turno
        API-->>C: 201 Created
    end
```

## 8.2 Secuencia CU-02 Reservar máquina

```mermaid
sequenceDiagram
    actor E as Estudiante
    participant CU as ReservarMaquina
    participant D as DirectorioInstitucional
    participant L as RepositorioLaboratorios
    participant T as RepositorioTurnos
    participant RR as RepositorioReservas
    participant P as PoliticaDeReservas
    participant N as Notificador

    E->>CU: ejecutar(estudiante, máquina, inicio, fin)
    CU->>D: es_estudiante_de_la_escuela
    CU->>L: obtener_maquina
    CU->>T: de_laboratorio(lab, franja)
    CU->>RR: de_maquina(franja) y de_estudiante
    CU->>P: verificar(...)
    P->>P: duración, pasado, laboratorio abierto, servicio, ocupada, activa, cuota
    alt falla
        P-->>CU: error de dominio
    else pasa
        CU->>RR: guardar(Reserva ACTIVA)
        CU->>N: notificar(confirmación y hora límite)
    end
```

## 8.3 Secuencia CU-03 Cerrar mes

```mermaid
sequenceDiagram
    participant Reloj as Trabajador (día 1, 02:00)
    participant CU as CerrarMes
    participant Ci as RepositorioCierres
    participant T as RepositorioTurnos
    participant Calc as CalculadoraDePago
    participant Tar as ProveedorDeTarifas
    participant X as ExportadorBecas
    participant N as Notificador

    Reloj->>CU: ejecutar(2026, 11)
    CU->>CU: Periodo.ya_termino(hoy)
    CU->>Ci: existe(periodo)
    CU->>T: entre(lunes de la 1.a semana, fin de la última)
    CU->>Calc: calcular(periodo, asistentes, turnos, Tar.vigente_en)
    loop por asistente, cronológico
        Calc->>Calc: horas reales, tope por semana
        Calc->>Tar: vigente_en(fecha del turno)
    end
    Calc-->>CU: líneas e incidencias
    CU->>CU: CierreMensual inmutable
    CU->>X: exportar(cierre)
    CU->>Ci: guardar(cierre)
    opt horas sin pagar o incidencias
        CU->>N: notificar(coordinador de Soporte)
    end
```

## 8.4 Máquina de estados del turno

```mermaid
stateDiagram-v2
    [*] --> ASIGNADO : asignar (3 reglas)
    ASIGNADO --> OFRECIDO : ofrecer (más de 24 h antes)
    OFRECIDO --> ASIGNADO : retirar / vencer / rechazar
    OFRECIDO --> ASIGNADO : aprobar cambio (nuevo responsable)
    ASIGNADO --> EN_CURSO : marcar entrada
    OFRECIDO --> EN_CURSO : marcar entrada
    EN_CURSO --> CUBIERTO : marcar salida
    ASIGNADO --> NO_CUBIERTO : terminó sin entrada / aviso al coordinador
    OFRECIDO --> NO_CUBIERTO : terminó sin entrada
    ASIGNADO --> VACANTE : baja o renuncia del responsable
    OFRECIDO --> VACANTE : baja o renuncia
    VACANTE --> ASIGNADO : reasignar
    CUBIERTO --> [*]
    NO_CUBIERTO --> [*]
```

Mientras un turno está `EN_CURSO` el laboratorio está abierto. Al pasar a `NO_CUBIERTO` o `VACANTE`, las reservas de esa franja se cancelan y se avisa a los estudiantes.

## 8.5 Máquina de estados de la reserva

```mermaid
stateDiagram-v2
    [*] --> ACTIVA : reservar
    ACTIVA --> EN_USO : llega antes de inicio + 15 min
    ACTIVA --> LIBERADA : no llega en 15 min (automático)
    ACTIVA --> CANCELADA : estudiante cancela / máquina dañada / turno caído
    EN_USO --> FINALIZADA : termina la franja
    EN_USO --> CANCELADA : máquina dañada
    LIBERADA --> [*]
    FINALIZADA --> [*]
    CANCELADA --> [*]
```

## 8.6 Máquina de estados de la oferta de turno

```mermaid
stateDiagram-v2
    [*] --> ABIERTA : ofrecer
    ABIERTA --> TOMADA : el primero la toma
    ABIERTA --> RETIRADA : quien ofreció la retira
    ABIERTA --> VENCIDA : 24 h antes del turno
    TOMADA --> APROBADA : coordinador aprueba (revalida traslape y tope)
    TOMADA --> RECHAZADA : coordinador rechaza sin razón
    APROBADA --> [*]
    RECHAZADA --> [*]
    RETIRADA --> [*]
    VENCIDA --> [*]
```

## 8.7 Máquina de estados del asistente

```mermaid
stateDiagram-v2
    [*] --> POSTULADO
    POSTULADO --> ENTREVISTADO : registrar entrevista
    POSTULADO --> RECHAZADO
    ENTREVISTADO --> ACTIVO : admitir con categoría y tope
    ENTREVISTADO --> RECHAZADO
    ACTIVO --> RENUNCIO : renuncia
    ACTIVO --> DADO_DE_BAJA : baja por Soporte
    ACTIVO --> FINALIZADO : termina el semestre
    RECHAZADO --> [*] : puede postularse el siguiente semestre
```

## 8.8 Actividad: procesos automáticos del trabajador

```mermaid
flowchart TD
    inicio([Cada minuto]) --> l1[Liberar reservas ACTIVAS con plazo vencido]
    l1 --> l2[Vencer ofertas ABIERTAS a menos de 24 h]
    l2 --> l3{¿Turno terminó sin entrada?}
    l3 -- Sí --> l4[Marcar NO_CUBIERTO y avisar al coordinador]
    l3 -- No --> l5
    l4 --> l5[Cancelar reservas de franjas sin turno vigente y avisar]
    l5 --> l6{¿Es día 1 y el mes anterior no está cerrado?}
    l6 -- Sí --> l7[Ejecutar CerrarMes]
    l6 -- No --> fin([Fin])
    l7 --> fin
```

Cada paso es idempotente y toma un `pg_advisory_lock` para que solo una instancia del trabajador lo ejecute.
