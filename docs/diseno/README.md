# Documento de diseño: CompuLab

Administración de los laboratorios de cómputo de la Escuela de Computación. Enunciado original: [`../enunciado.md`](../enunciado.md). Documento entregado (copia del Google Doc): [PDF](../entrega/DisenoSoftware_CompuLab.pdf) y [DOCX](../entrega/DisenoSoftware_CompuLab.docx).

| # | Sección | Archivo |
|---|---|---|
| 1 | Requerimientos, contexto y alcance | [01-requerimientos.md](01-requerimientos.md) |
| 2 | Casos de uso y contratos | [02-casos-de-uso.md](02-casos-de-uso.md) |
| 3 | Atributos de calidad | [03-atributos-de-calidad.md](03-atributos-de-calidad.md) |
| 4 | Restricciones tecnológicas | [04-restricciones.md](04-restricciones.md) |
| 5 | Arquitectura | [05-arquitectura.md](05-arquitectura.md) |
| 6 | Decisiones (ADR) | [adr/](adr/) |
| 7 | Componentes | [06-componentes.md](06-componentes.md) |
| 8 | Clases | [07-clases.md](07-clases.md) |
| 9 | Comportamiento | [08-comportamiento.md](08-comportamiento.md) |
| 10 | Patrones | [09-patrones.md](09-patrones.md) |
| 11 | Diseño de base de datos | [10-diseno-bd.md](10-diseno-bd.md) y [`db/schema.sql`](../../db/schema.sql) |
| 12 | Descripción y justificación UX/UI | [11-ux-ui.md](11-ux-ui.md) |
| 13 | Trazabilidad | [12-trazabilidad.md](12-trazabilidad.md) |
| 14 | Evaluación grupal | [13-evaluacion-grupal.md](13-evaluacion-grupal.md) |
| 15 | Bitácora individual | [14-bitacora-individual.md](14-bitacora-individual.md) |

## Decisiones de arquitectura

| ADR | Decisión |
|---|---|
| [001](adr/ADR-001-monolito-modular-hexagonal.md) | Monolito modular con arquitectura hexagonal |
| [002](adr/ADR-002-python-fastapi.md) | Python 3.12 y FastAPI |
| [003](adr/ADR-003-postgresql-exclusion.md) | PostgreSQL 14 con restricciones de exclusión |
| [004](adr/ADR-004-tarifas-como-datos.md) | Tarifas como datos con vigencia |
| [005](adr/ADR-005-cierre-inmutable.md) | Cierre mensual inmutable |
| [006](adr/ADR-006-notificaciones-outbox.md) | Notificaciones con bandeja de salida |
| [007](adr/ADR-007-identidad-oidc.md) | Identidad delegada con Keycloak |
| [008](adr/ADR-008-frontend-pwa.md) | Front end con Next.js, React y Tailwind CSS |
| [009](adr/ADR-009-funciones-de-aptitud.md) | Funciones de aptitud en el build |

Los diagramas están en Mermaid y se ven directamente en GitHub.
