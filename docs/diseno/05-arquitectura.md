# 5. Arquitectura

## 5.1 Estilo

**Monolito modular con arquitectura hexagonal (puertos y adaptadores)**, desplegado como varias réplicas sin estado más un trabajador de tareas programadas (ADR-001). Los módulos de negocio son Reclutamiento, Horario, Reservas y Pagos; comparten la base de datos pero cada uno es dueño de sus tablas.

Regla de dependencias, verificada en el build por una función de aptitud:

```
infraestructura  ->  aplicacion  ->  dominio
```

El dominio no conoce a nadie. La aplicación conoce al dominio y declara puertos. La infraestructura implementa los puertos.

## 5.2 Contexto (C4 nivel 1)

```mermaid
flowchart TB
    soporte([Coordinador de Soporte])
    coord([Coordinadores de laboratorio])
    asis([Asistentes])
    est([Estudiantes])
    sistema[CompuLab<br/>Reclutamiento, horario,<br/>reservas y pagos]
    dir[[Directorio institucional<br/>Centro de Cómputo]]
    correo[[SMTP institucional]]
    becas[[Oficina de Becas]]

    soporte & coord & asis & est -->|HTTPS| sistema
    sistema -->|OIDC / LDAP| dir
    sistema -->|correo| correo
    sistema -->|archivo CSV mensual| becas
```

## 5.3 Contenedores (C4 nivel 2)

```mermaid
flowchart TB
    nav([Navegador o PWA])
    subgraph TEC[Infraestructura del TEC: contenedores Linux]
        haproxy[HAProxy<br/>balanceo y TLS]
        web[Next.js<br/>front end React]
        api1[API FastAPI<br/>réplica 1]
        api2[API FastAPI<br/>réplica 2]
        worker[Trabajador<br/>tareas programadas y outbox]
        kc[Keycloak<br/>OIDC]
        subgraph BD[PostgreSQL 14 con Patroni]
            pg1[(Primaria)]
            pg2[(Réplica en streaming)]
        end
        obs[Prometheus + Grafana + Loki]
        archivos[(Volumen de archivos para Becas)]
    end
    dir[[Directorio LDAP]]
    smtp[[SMTP]]

    nav --> haproxy
    haproxy --> web & api1 & api2 & kc
    api1 & api2 --> pg1
    api1 & api2 -.lecturas de reportes.-> pg2
    worker --> pg1
    worker --> smtp
    worker --> archivos
    kc --> dir
    pg1 --> pg2
    api1 & api2 & worker -.métricas.-> obs
```

| Contenedor | Responsabilidad | Escala |
|---|---|---|
| Next.js | Front end React con páginas prerenderizadas estáticamente y el manifiesto PWA | 2 réplicas |
| API FastAPI | Casos de uso síncronos; valida token OIDC; autoriza por rol | 2 o más réplicas, sin estado |
| Trabajador | Cierre del mes, vencimiento de ofertas, liberación de reservas, turnos no cubiertos, envío de notificaciones (outbox) | 1 activa + 1 en espera; exclusión por `pg_advisory_lock` |
| PostgreSQL 14 | Fuente de verdad; restricciones de integridad | Primaria + réplica, conmutación con Patroni |
| Keycloak | Inicio de sesión institucional | 2 réplicas |

## 5.4 Vista lógica por capas

```mermaid
flowchart LR
    subgraph infraestructura
        http[Rutas FastAPI]
        repos[Repositorios PostgreSQL]
        reloj[RelojDelSistema]
        csv[ExportadorBecasCsv]
        outbox[NotificadorOutbox]
        dirad[DirectorioOIDC]
    end
    subgraph aplicacion
        casos[AsignarTurno<br/>ReservarMaquina<br/>CerrarMes]
        puertos[[Puertos: Protocol]]
    end
    subgraph dominio
        ent[Asistente, Turno, Reserva,<br/>Maquina, OfertaDeTurno,<br/>Tarifario, CierreMensual]
        serv[ReglasDeAsignacion<br/>PoliticaDeReservas<br/>CalculadoraDePago]
    end
    http --> casos
    casos --> puertos
    casos --> serv
    serv --> ent
    repos & reloj & csv & outbox & dirad -.implementan.-> puertos
```

## 5.5 Despliegue y operación

- Imágenes construidas en el CI; el build falla si fallan las funciones de aptitud o las pruebas.
- Variables de entorno para conexión y secretos (gestionados por el TEC); nada sensible en el repositorio.
- Migraciones de esquema versionadas (Alembic) ejecutadas antes de cada despliegue.
- Despliegue progresivo: se reemplaza una réplica de la API a la vez.
- Respaldos: `pg_basebackup` diario y archivado continuo de WAL; restauración probada cada semestre.

## 5.6 Cómo se cumplen los atributos clave

| Atributo | Mecanismo arquitectónico |
|---|---|
| Rapidez | Consultas acotadas por semana con índices; API asíncrona; front end estático en caché |
| Alta disponibilidad | Réplicas sin estado, Patroni, trabajador en espera, verificaciones de salud |
| No afectarse por matrícula o finales | Recursos reservados por contenedor, base propia, sin dependencias síncronas con sistemas de matrícula; la sesión OIDC se valida localmente con la llave pública |
| Integridad del horario | Reglas en el dominio y restricción de exclusión en la base como segunda barrera |
| Tarifas cambiantes | Datos con vigencia, no código |
