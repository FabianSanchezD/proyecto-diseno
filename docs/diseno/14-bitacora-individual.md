# 14. Bitácora individual

> Cada integrante mantiene su propia bitácora y registra lo que realmente hizo.

## Plantilla de entrada

| Fecha | Horas | Actividad | Resultado o artefacto | Decisiones o problemas |
|---|---|---|---|---|
| AAAA-MM-DD | | | | |

## Integrante 1: Santiago Villarreal Arley

| Fecha | Horas | Actividad | Resultado o artefacto | Decisiones o problemas |
|---|---|---|---|---|
| 2026-11-29 | | Armé el esqueleto del núcleo en Python con las capas dominio, aplicación e infraestructura, los puertos y los dobles de prueba | Paquete compulab y pruebas/dobles.py | Declaré de una vez los puertos de Reservar máquina y Cerrar el mes para que entraran sin tocar lo que ya estaba |
| 2026-11-29 | | Programé Asignar turno con sus reglas: permisos, asistente activo, traslape entre laboratorios, tope semanal y disponibilidad declarada | asignar_turno.py y sus pruebas, una por poscondición y por extensión | Nombré las pruebas con el número de poscondición o extensión para poder armar la trazabilidad |
| 2026-11-29 | | Hice las dos funciones de aptitud (regla de capas y dominio sin reloj ni entrada y salida) y el workflow de pruebas | aptitud/ y pruebas.yml, 39 pruebas en verde | Cada función tiene una prueba que le planta una violación y exige que la encuentre |
| 2026-11-29 | | Escribí mis secciones del documento: requerimientos, casos de uso, atributos de calidad, restricciones, arquitectura, ADRs, componentes, clases y comportamiento de Asignar turno | Documento de secciones y 9 diagramas en Mermaid | |
| 2026-11-29 | | Hice la pantalla Armar horario con las reglas en vivo | front/horario.html y la captura | Fabián la pasó después a Next.js |
| 2026-11-29 | | Dejé una guía para integrar mi parte con Reservar máquina y Cerrar el mes | PARA_FABIAN.md con las decisiones de UX y las filas de trazabilidad | |
| 2026-11-30 | | Revisé el repositorio integrado contra el enunciado | Corrí las pruebas (95 en verde) y las funciones de aptitud | |

**Total de horas:**

**Reflexión personal:** qué aprendí, qué aporté, qué mejoraría.

## Integrante 2: Fabián Sánchez Durán

| Fecha | Horas | Actividad | Resultado o artefacto | Decisiones o problemas |
|---|---|---|---|---|
| 2026-11-30 | | Creé el repositorio privado, limpié el enunciado y configuré el proyecto Python con pytest | Repositorio proyecto-diseno, docs/enunciado.md y pyproject.toml | Rama main y commits atómicos para que el historial cuente cómo se construyó |
| 2026-11-30 | | Modelé el dominio: objetos de valor de tiempo, errores, asistentes, usuarios, laboratorios, máquinas, turnos, ofertas, reservas, tarifario y cierre | src/compulab/dominio/ | Decimal para horas y dinero; atributos privados con __slots__ e invariantes en el constructor |
| 2026-11-30 | | Integré Asignar turno de Santiago con los mismos puertos y dobles de prueba | asignar_turno.py y tests/dobles.py unificados | Pasé sus dobles a tests/dobles.py y su workflow a build.yml |
| 2026-11-30 | | Programé Reservar máquina (CU-02) y Cerrar mes (CU-03) con una prueba por poscondición y por extensión | reservar_maquina.py, cerrar_mes.py y sus pruebas | Las horas sobre el tope son las últimas en orden cronológico; una semana partida usa el tope de la semana completa |
| 2026-11-30 | | Hice los adaptadores: reloj del sistema, exportador CSV para Becas y notificador | src/compulab/infraestructura/ y sus pruebas | El CSV usa punto y coma y nunca sobrescribe un archivo existente |
| 2026-11-30 | | Diseñé la base de datos en PostgreSQL 14 y la validé en una instancia local | db/schema.sql y sección 10 | Exclusión con btree_gist contra traslapes y trigger que vuelve inmutable el cierre |
| 2026-11-30 | | Escribí patrones, diseño de BD, UX/UI y trazabilidad, e integré las secciones de Santiago | docs/diseno/ con ADR-001 a ADR-009 | La trazabilidad apunta a nombres reales de pruebas |
| 2026-11-30 | | Pasé las pantallas a Next.js 16, React 19 y Tailwind CSS 4 | frontend/ con panel, horario, reservas y cierre; ADR-008 actualizado | Las reglas del cliente solo dan retroalimentación; la validación que vale es la del servidor |
| 2026-11-30 | | Agregué el build del front end al CI | Job frontend con lint y build en GitHub Actions; CI en verde | |
| 2026-11-30 | | Revisé el documento contra el repositorio y copié la versión final al repositorio | Documento en docs/entrega/; 95 pruebas y funciones de aptitud en verde | |

**Total de horas:**

**Reflexión personal:**
