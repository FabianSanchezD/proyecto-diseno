# 10. Diseño de la base de datos

Motor: **PostgreSQL 14** (restricción R-02). El script completo está en [`db/schema.sql`](../../db/schema.sql); se validó creando el esquema en una instancia limpia y comprobando que la restricción de traslape y el trigger de cierre inmutable rechazan los casos prohibidos.

## 10.1 Modelo entidad relación

```mermaid
erDiagram
    CAMPUS ||--o{ LABORATORIO : tiene
    LABORATORIO ||--o{ MAQUINA : tiene
    LABORATORIO ||--o{ USUARIO : "coordina (rol)"
    MAQUINA ||--o{ PERIODO_FUERA_DE_SERVICIO : registra
    CONVOCATORIA ||--o{ POSTULACION : recibe
    USUARIO ||--o{ POSTULACION : presenta
    POSTULACION ||--o{ POSTULACION_BLOQUE : declara
    POSTULACION ||--o{ POSTULACION_LABORATORIO : prefiere
    POSTULACION ||--o{ ENTREVISTA : tiene
    POSTULACION ||--o| ASISTENTE : "se convierte en"
    USUARIO ||--o| ASISTENTE : es
    ASISTENTE ||--o{ HISTORIAL_TOPE : cambia
    LABORATORIO ||--o{ TURNO : programa
    ASISTENTE ||--o{ TURNO : "responsable de"
    TURNO ||--o| MARCA : registra
    TURNO ||--o{ OFERTA_TURNO : "se ofrece en"
    USUARIO ||--o{ RESERVA : hace
    MAQUINA ||--o{ RESERVA : "se reserva en"
    TARIFARIO ||--|{ TARIFA_CATEGORIA : define
    CIERRE_MENSUAL ||--o{ LINEA_PAGO : contiene
    CIERRE_MENSUAL ||--o{ INCIDENCIA_CIERRE : reporta
    CIERRE_MENSUAL ||--o{ CONSTANCIA_CIERRE : "corregido por fuera"
    ASISTENTE ||--o{ LINEA_PAGO : cobra
    TARIFARIO ||--o{ LINEA_PAGO : "aplicada en"
    USUARIO ||--o{ NOTIFICACION : recibe

    TURNO {
        bigserial id PK
        text laboratorio_id FK
        text asistente_id FK "NULL solo si vacante"
        timestamptz inicio
        timestamptz fin
        estado_turno estado
        boolean fuera_de_disponibilidad_aceptado
        integer version
    }
    RESERVA {
        bigserial id PK
        text estudiante_id FK
        text maquina_id FK
        timestamptz inicio
        timestamptz fin "máximo 2 h"
        estado_reserva estado
    }
    ASISTENTE {
        text id PK
        text carne
        categoria_asistente categoria
        numeric tope_horas_semanales
        estado_asistente estado
    }
    CIERRE_MENSUAL {
        smallint anio PK
        smallint mes PK
        timestamptz cerrado_en
        text archivo_becas
        numeric total
    }
```

## 10.2 Cómo la base protege las reglas

| Regla | Mecanismo en PostgreSQL |
|---|---|
| Sin traslapes de turnos para el mismo asistente, en cualquier laboratorio | `EXCLUDE USING gist (asistente_id WITH =, tstzrange(inicio, fin) WITH &&)` sobre turnos vigentes |
| Exactamente un responsable por turno | `CHECK ((estado = 'vacante') = (asistente_id IS NULL))` |
| Un turno ocurre en un solo día | `CHECK` sobre la fecha local de inicio y fin |
| Una máquina no se reserva dos veces | `EXCLUDE USING gist (maquina_id WITH =, tstzrange(inicio, fin) WITH &&)` sobre reservas vigentes |
| Reserva de máximo 2 horas | `CHECK (fin - inicio <= interval '2 hours')` |
| Una postulación por estudiante y semestre | `UNIQUE (convocatoria_id, estudiante_id)`; el semestre siguiente es otra convocatoria |
| Una sola oferta vigente por turno | Índice único parcial |
| Un mes se cierra una vez | Llave primaria `(anio, mes)` |
| Un mes cerrado no se corrige | Triggers que impiden `UPDATE` y `DELETE` en cierre, líneas, incidencias y constancias |
| Tope semanal y cuota de 6 h | No son expresables como restricción simple: se verifican en el dominio dentro de una transacción `SERIALIZABLE` con reintento |

## 10.3 Decisiones

- **`timestamptz`** para todos los instantes; la aplicación trabaja en hora de Costa Rica.
- **`numeric`** para horas y dinero; nunca punto flotante.
- **Enumeraciones** de PostgreSQL para estados: valores válidos garantizados por la base.
- **Historial en lugar de sobrescribir:** `historial_tope`, `periodo_fuera_de_servicio`, `tarifario` por vigencia.
- **Bandeja de salida** (`notificacion`) escrita en la misma transacción que la operación (ADR-006).
- **Vista materializada** `uso_maquinas_semanal` para el reporte de presupuesto, consultada en la réplica.
- **Particionado futuro:** `reserva` y `bitacora_auditoria` pueden particionarse por año con particiones declarativas si el volumen crece.

## 10.4 Índices principales

| Índice | Consulta que acelera |
|---|---|
| `turno (laboratorio_id, inicio)` | Horario semanal de un laboratorio; laboratorio abierto en una franja |
| `turno (asistente_id, inicio)` | Traslape y tope del asistente en la semana |
| `reserva (estudiante_id, inicio)` | Reserva activa y cuota semanal |
| `reserva (inicio) WHERE estado = 'activa'` | Liberación automática a los 15 minutos |
| `notificacion (creada_en) WHERE enviada_en IS NULL` | Envío de pendientes |
