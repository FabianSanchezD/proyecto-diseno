# 4. Restricciones tecnológicas

Las pone la Escuela y no son negociables por el equipo.

| Id | Restricción | Impacto en el diseño |
|---|---|---|
| R-01 | Despliegue en la infraestructura del TEC: contenedores Linux | Todo se empaqueta como imágenes OCI; orquestación con Docker Compose o Kubernetes del TEC; sin servicios administrados de nube |
| R-02 | PostgreSQL versión 14 | Se usan solo funciones disponibles en 14: `btree_gist`, `EXCLUDE`, rangos `tstzrange`, particiones declarativas. Nada de `MERGE` (llega en 15) |
| R-03 | Sin presupuesto para nube externa | Correo por el SMTP institucional; notificaciones push con Web Push (estándar abierto); sin colas administradas |
| R-04 | Sin presupuesto para licencias: todo código abierto | Python 3.12, FastAPI, SQLAlchemy, psycopg 3, Next.js, React, Tailwind CSS, Keycloak, HAProxy, Patroni, Prometheus y Grafana |
| R-05 | Integración con el directorio institucional del Centro de Cómputo | Autenticación delegada; CompuLab no guarda contraseñas |
| R-06 | Becas no usa el sistema | Se le entrega un archivo (CSV separado por punto y coma, UTF-8); el tope lo registra Soporte |
| R-07 | Fecha de entrega fija | El núcleo ejecutable cubre tres casos de uso; el resto queda diseñado |

## Stack resultante

| Capa | Tecnología | Licencia |
|---|---|---|
| Front end | Next.js 16 (App Router) con React 19, TypeScript y Tailwind CSS 4, instalable como PWA | MIT |
| API | Python 3.12 + FastAPI + Uvicorn | MIT / BSD |
| Dominio y aplicación | Python puro, sin dependencias | Propia |
| Persistencia | PostgreSQL 14 + psycopg 3 | PostgreSQL / LGPL |
| Tareas programadas | Contenedor trabajador con APScheduler y bloqueo consultivo de PostgreSQL | MIT |
| Identidad | Keycloak (OIDC) federado al directorio LDAP | Apache 2.0 |
| Balanceo y alta disponibilidad | HAProxy, Patroni, etcd | GPL / MIT / Apache 2.0 |
| Observabilidad | Prometheus, Grafana, Loki | Apache 2.0 / AGPL |
| Pruebas y build | pytest, GitHub Actions o GitLab CI del TEC | MIT |
