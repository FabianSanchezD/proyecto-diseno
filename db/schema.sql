-- CompuLab: esquema para PostgreSQL 14.
-- Las reglas de negocio viven en el dominio; la base agrega una segunda
-- barrera para lo que no puede fallar aunque haya concurrencia.

CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Catalogos y personas ---------------------------------------------------

CREATE TYPE rol_usuario AS ENUM
    ('coordinador_soporte', 'coordinador_laboratorio', 'asistente', 'estudiante');
CREATE TYPE categoria_asistente AS ENUM ('A', 'B');
CREATE TYPE estado_asistente AS ENUM ('activo', 'renuncio', 'dado_de_baja', 'finalizado');
CREATE TYPE estado_postulacion AS ENUM ('recibida', 'entrevista', 'admitida', 'rechazada');
CREATE TYPE estado_turno AS ENUM
    ('asignado', 'ofrecido', 'en_curso', 'cubierto', 'no_cubierto', 'vacante');
CREATE TYPE estado_oferta AS ENUM
    ('abierta', 'tomada', 'aprobada', 'rechazada', 'retirada', 'vencida');
CREATE TYPE estado_reserva AS ENUM ('activa', 'en_uso', 'finalizada', 'liberada', 'cancelada');
CREATE TYPE estado_maquina AS ENUM ('en_servicio', 'fuera_de_servicio');

CREATE TABLE campus (
    id          smallserial PRIMARY KEY,
    nombre      text NOT NULL UNIQUE
);

CREATE TABLE laboratorio (
    id          text PRIMARY KEY,
    nombre      text NOT NULL,
    campus_id   smallint NOT NULL REFERENCES campus (id)
);

CREATE TABLE usuario (
    id              text PRIMARY KEY,           -- identificador del directorio institucional
    nombre          text NOT NULL,
    correo          text NOT NULL UNIQUE,
    rol             rol_usuario NOT NULL,
    laboratorio_id  text REFERENCES laboratorio (id),
    CONSTRAINT coordinador_con_laboratorio CHECK (
        (rol = 'coordinador_laboratorio' AND laboratorio_id IS NOT NULL)
        OR (rol <> 'coordinador_laboratorio')
    )
);

CREATE TABLE maquina (
    id              text PRIMARY KEY,
    laboratorio_id  text NOT NULL REFERENCES laboratorio (id),
    estado          estado_maquina NOT NULL DEFAULT 'en_servicio'
);

-- Historial para el reporte de presupuesto (CU-14).
CREATE TABLE periodo_fuera_de_servicio (
    id              bigserial PRIMARY KEY,
    maquina_id      text NOT NULL REFERENCES maquina (id),
    desde           timestamptz NOT NULL,
    hasta           timestamptz,
    reportado_por   text NOT NULL REFERENCES usuario (id),
    reparado_por    text REFERENCES usuario (id),
    CHECK (hasta IS NULL OR hasta > desde)
);

-- Reclutamiento -----------------------------------------------------------

CREATE TABLE convocatoria (
    id          serial PRIMARY KEY,
    semestre    text NOT NULL UNIQUE,          -- p. ej. 2027-I
    abre        date NOT NULL,
    cierra      date NOT NULL,
    CHECK (cierra >= abre)
);

CREATE TABLE postulacion (
    id              bigserial PRIMARY KEY,
    convocatoria_id integer NOT NULL REFERENCES convocatoria (id),
    estudiante_id   text NOT NULL REFERENCES usuario (id),
    estado          estado_postulacion NOT NULL DEFAULT 'recibida',
    recibida_en     timestamptz NOT NULL DEFAULT now(),
    UNIQUE (convocatoria_id, estudiante_id)    -- una por semestre; un rechazado vuelve en el siguiente
);

CREATE TABLE postulacion_bloque (
    postulacion_id  bigint NOT NULL REFERENCES postulacion (id) ON DELETE CASCADE,
    dia_semana      smallint NOT NULL CHECK (dia_semana BETWEEN 0 AND 6),
    desde           time NOT NULL,
    hasta           time NOT NULL,
    CHECK (hasta > desde),
    PRIMARY KEY (postulacion_id, dia_semana, desde)
);

CREATE TABLE postulacion_laboratorio (
    postulacion_id  bigint NOT NULL REFERENCES postulacion (id) ON DELETE CASCADE,
    laboratorio_id  text NOT NULL REFERENCES laboratorio (id),
    PRIMARY KEY (postulacion_id, laboratorio_id)
);

CREATE TABLE entrevista (
    id              bigserial PRIMARY KEY,
    postulacion_id  bigint NOT NULL REFERENCES postulacion (id),
    entrevistador_id text NOT NULL REFERENCES usuario (id),
    realizada_en    timestamptz NOT NULL,
    resultado       text NOT NULL,
    notas           text
);

CREATE TABLE asistente (
    id                    text PRIMARY KEY REFERENCES usuario (id),
    postulacion_id        bigint NOT NULL UNIQUE REFERENCES postulacion (id),
    carne                 text NOT NULL,
    categoria             categoria_asistente NOT NULL,
    tope_horas_semanales  numeric(5, 2) NOT NULL CHECK (tope_horas_semanales > 0),
    estado                estado_asistente NOT NULL DEFAULT 'activo',
    admitido_en           timestamptz NOT NULL DEFAULT now(),
    finalizado_en         timestamptz
);

-- Cada corrección del tope que pide Becas queda registrada.
CREATE TABLE historial_tope (
    id              bigserial PRIMARY KEY,
    asistente_id    text NOT NULL REFERENCES asistente (id),
    tope_anterior   numeric(5, 2) NOT NULL,
    tope_nuevo      numeric(5, 2) NOT NULL CHECK (tope_nuevo > 0),
    cambiado_por    text NOT NULL REFERENCES usuario (id),
    cambiado_en     timestamptz NOT NULL DEFAULT now()
);

-- Horario -----------------------------------------------------------------

CREATE TABLE turno (
    id                     bigserial PRIMARY KEY,
    laboratorio_id         text NOT NULL REFERENCES laboratorio (id),
    asistente_id           text REFERENCES asistente (id),
    inicio                 timestamptz NOT NULL,
    fin                    timestamptz NOT NULL,
    estado                 estado_turno NOT NULL DEFAULT 'asignado',
    fuera_de_disponibilidad_aceptado boolean NOT NULL DEFAULT false,
    creado_por             text NOT NULL REFERENCES usuario (id),
    version                integer NOT NULL DEFAULT 1,       -- bloqueo optimista
    CHECK (fin > inicio),
    CHECK ((inicio AT TIME ZONE 'America/Costa_Rica')::date
           = (fin AT TIME ZONE 'America/Costa_Rica')::date),  -- un solo día
    CHECK ((estado = 'vacante') = (asistente_id IS NULL)),   -- exactamente un responsable
    -- Regla 1 como segunda barrera: nadie con dos turnos vigentes traslapados.
    CONSTRAINT turno_sin_traslape EXCLUDE USING gist (
        asistente_id WITH =,
        tstzrange(inicio, fin) WITH &&
    ) WHERE (estado IN ('asignado', 'ofrecido', 'en_curso', 'cubierto'))
);
CREATE INDEX turno_laboratorio_inicio ON turno (laboratorio_id, inicio);
CREATE INDEX turno_asistente_inicio ON turno (asistente_id, inicio);

CREATE TABLE marca (
    turno_id    bigint PRIMARY KEY REFERENCES turno (id),
    entrada     timestamptz NOT NULL,
    salida      timestamptz,
    CHECK (salida IS NULL OR salida > entrada)
);

CREATE TABLE oferta_turno (
    id            bigserial PRIMARY KEY,
    turno_id      bigint NOT NULL REFERENCES turno (id),
    ofertante_id  text NOT NULL REFERENCES asistente (id),
    tomador_id    text REFERENCES asistente (id),
    estado        estado_oferta NOT NULL DEFAULT 'abierta',
    ofrecida_en   timestamptz NOT NULL DEFAULT now(),
    vence_en      timestamptz NOT NULL,
    resuelta_por  text REFERENCES usuario (id),
    CHECK (tomador_id IS NULL OR tomador_id <> ofertante_id)
);
-- Una sola oferta abierta o tomada por turno.
CREATE UNIQUE INDEX oferta_vigente_por_turno ON oferta_turno (turno_id)
    WHERE estado IN ('abierta', 'tomada');

-- Reservas ----------------------------------------------------------------

CREATE TABLE reserva (
    id              bigserial PRIMARY KEY,
    estudiante_id   text NOT NULL REFERENCES usuario (id),
    maquina_id      text NOT NULL REFERENCES maquina (id),
    inicio          timestamptz NOT NULL,
    fin             timestamptz NOT NULL,
    estado          estado_reserva NOT NULL DEFAULT 'activa',
    motivo_cancelacion text,
    creada_en       timestamptz NOT NULL DEFAULT now(),
    CHECK (fin > inicio),
    CHECK (fin - inicio <= interval '2 hours'),
    CHECK ((estado = 'cancelada') = (motivo_cancelacion IS NOT NULL)),
    -- Una máquina no se reserva dos veces en la misma franja.
    CONSTRAINT reserva_sin_traslape EXCLUDE USING gist (
        maquina_id WITH =,
        tstzrange(inicio, fin) WITH &&
    ) WHERE (estado IN ('activa', 'en_uso'))
);
CREATE INDEX reserva_estudiante_inicio ON reserva (estudiante_id, inicio);
-- Para el proceso que libera a los 15 minutos.
CREATE INDEX reserva_activas_por_inicio ON reserva (inicio) WHERE estado = 'activa';

-- Pagos -------------------------------------------------------------------

CREATE TABLE tarifario (
    id                  serial PRIMARY KEY,
    vigente_desde       date NOT NULL UNIQUE,
    recargo_porcentaje  numeric(5, 2) NOT NULL CHECK (recargo_porcentaje >= 0),
    registrado_por      text NOT NULL REFERENCES usuario (id),
    registrado_en       timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE tarifa_categoria (
    tarifario_id    integer NOT NULL REFERENCES tarifario (id),
    categoria       categoria_asistente NOT NULL,
    monto_por_hora  numeric(10, 2) NOT NULL CHECK (monto_por_hora > 0),
    PRIMARY KEY (tarifario_id, categoria)
);

CREATE TABLE cierre_mensual (
    anio            smallint NOT NULL,
    mes             smallint NOT NULL CHECK (mes BETWEEN 1 AND 12),
    cerrado_en      timestamptz NOT NULL,
    archivo_becas   text NOT NULL,
    total           numeric(12, 2) NOT NULL,
    PRIMARY KEY (anio, mes)                     -- un mes se cierra una sola vez
);

CREATE TABLE linea_pago (
    anio              smallint NOT NULL,
    mes               smallint NOT NULL,
    asistente_id      text NOT NULL REFERENCES asistente (id),
    categoria         categoria_asistente NOT NULL,
    tarifario_id      integer NOT NULL REFERENCES tarifario (id),
    horas_base        numeric(6, 2) NOT NULL CHECK (horas_base >= 0),
    horas_recargo     numeric(6, 2) NOT NULL CHECK (horas_recargo >= 0),
    horas_no_pagadas  numeric(6, 2) NOT NULL CHECK (horas_no_pagadas >= 0),
    monto             numeric(12, 2) NOT NULL CHECK (monto >= 0),
    PRIMARY KEY (anio, mes, asistente_id),
    FOREIGN KEY (anio, mes) REFERENCES cierre_mensual (anio, mes)
);

CREATE TABLE incidencia_cierre (
    id            bigserial PRIMARY KEY,
    anio          smallint NOT NULL,
    mes           smallint NOT NULL,
    asistente_id  text NOT NULL REFERENCES asistente (id),
    turno_id      bigint REFERENCES turno (id),
    descripcion   text NOT NULL,
    FOREIGN KEY (anio, mes) REFERENCES cierre_mensual (anio, mes)
);

-- Correcciones hechas por fuera del sistema: solo se agregan.
CREATE TABLE constancia_cierre (
    id            bigserial PRIMARY KEY,
    anio          smallint NOT NULL,
    mes           smallint NOT NULL,
    descripcion   text NOT NULL,
    registrada_por text NOT NULL REFERENCES usuario (id),
    registrada_en timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (anio, mes) REFERENCES cierre_mensual (anio, mes)
);

-- Un mes cerrado no se modifica ni se borra (ADR-005).
CREATE FUNCTION impedir_cambios_en_cierre() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'un mes cerrado no se corrige: registre una constancia';
END;
$$;

CREATE TRIGGER cierre_inmutable BEFORE UPDATE OR DELETE ON cierre_mensual
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();
CREATE TRIGGER linea_inmutable BEFORE UPDATE OR DELETE ON linea_pago
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();
CREATE TRIGGER incidencia_inmutable BEFORE UPDATE OR DELETE ON incidencia_cierre
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();
CREATE TRIGGER constancia_inmutable BEFORE UPDATE OR DELETE ON constancia_cierre
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();

-- Transversal -------------------------------------------------------------

-- Bandeja de salida de notificaciones (ADR-006).
CREATE TABLE notificacion (
    id              bigserial PRIMARY KEY,
    destinatario_id text NOT NULL REFERENCES usuario (id),
    asunto          text NOT NULL,
    cuerpo          text NOT NULL,
    creada_en       timestamptz NOT NULL DEFAULT now(),
    enviada_en      timestamptz,
    intentos        smallint NOT NULL DEFAULT 0
);
CREATE INDEX notificacion_pendiente ON notificacion (creada_en) WHERE enviada_en IS NULL;

CREATE TABLE bitacora_auditoria (
    id          bigserial PRIMARY KEY,
    usuario_id  text REFERENCES usuario (id),
    accion      text NOT NULL,
    entidad     text NOT NULL,
    entidad_id  text NOT NULL,
    detalle     jsonb NOT NULL DEFAULT '{}',
    ocurrida_en timestamptz NOT NULL DEFAULT now()
);

-- Reporte de uso por laboratorio y semana (CU-14), refrescado cada noche.
CREATE MATERIALIZED VIEW uso_maquinas_semanal AS
SELECT
    m.laboratorio_id,
    date_trunc('week', r.inicio) AS semana,
    count(DISTINCT r.maquina_id)                              AS maquinas_usadas,
    sum(extract(epoch FROM (r.fin - r.inicio)) / 3600.0)      AS horas_reservadas,
    count(*) FILTER (WHERE r.estado = 'liberada')             AS no_presentados
FROM reserva r
JOIN maquina m ON m.id = r.maquina_id
WHERE r.estado IN ('finalizada', 'en_uso', 'liberada')
GROUP BY m.laboratorio_id, date_trunc('week', r.inicio);
