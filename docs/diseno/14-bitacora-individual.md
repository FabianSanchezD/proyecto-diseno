# 14. Bitácora individual

> Cada integrante mantiene su propia bitácora y registra lo que realmente hizo.

## Plantilla de entrada

| Fecha | Horas | Actividad | Resultado o artefacto | Decisiones o problemas |
|---|---|---|---|---|
| AAAA-MM-DD | | | | |

## Integrante 1: Santiago Villarreal Arley

| Fecha | Horas | Actividad | Resultado o artefacto | Decisiones o problemas |
|---|---|---|---|---|
| 2026-11-28 | 2 | Armé el esqueleto del núcleo en Python con las capas dominio, aplicación e infraestructura, los puertos y los dobles de prueba | src/compulab/ y tests/dobles.py | Declaré de una vez los puertos de Reservar máquina y Cerrar el mes para que entraran sin tocar lo que ya estaba |
| 2026-11-28 | 3 | Programé Asignar turno con sus reglas: permisos, asistente activo, traslape entre laboratorios, tope semanal y disponibilidad declarada | src/compulab/aplicacion/asignar_turno.py y tests/aplicacion/test_asignar_turno.py, una prueba por poscondición y por extensión | Nombré las pruebas con el número de poscondición o extensión para poder armar la trazabilidad |
| 2026-11-29 | 2 | Hice las dos funciones de aptitud (regla de capas y dominio sin reloj ni entrada y salida) y el workflow del build | aptitud/reglas.py, tests/aptitud/test_funciones_de_aptitud.py y .github/workflows/build.yml; 39 pruebas en verde | Cada función tiene una prueba que le planta una violación y exige que la encuentre |
| 2026-11-29 | 3 | Escribí mis secciones del documento: requerimientos, casos de uso, atributos de calidad, restricciones, arquitectura, ADR, componentes, clases y comportamiento de Asignar turno | docs/diseno/01 a 08, docs/diseno/adr/ y 9 diagramas en Mermaid | |
| 2026-11-29 | 2 | Hice la pantalla Armar horario con las reglas en vivo | frontend/app/horario/page.tsx, frontend/components/horario/ y la captura (Figura 18) | La hice primero en HTML; Fabián la pasó después a Next.js |
| 2026-11-30 | 1,5 | Dejé listas las decisiones de UX y las filas de trazabilidad de Asignar turno para integrar mi parte con Reservar máquina y Cerrar el mes | docs/diseno/11-ux-ui.md y docs/diseno/12-trazabilidad.md | |
| 2026-11-30 | 2 | Revisé el repositorio integrado contra el enunciado | Corrí las pruebas (95 en verde) y las funciones de aptitud | |

**Total de horas:** 15,5 h (5 h el 28, 7 h el 29 y 3,5 h el 30 de noviembre)

**Reflexión personal:** Aprendí a trabajar en equipo en un proyecto de software real, aplicando patrones de ingeniería y cuidando la calidad desde el inicio. Mi parte tenía que servirle a Fabián, así que separé el dominio de la infraestructura con puertos y adaptadores y dejé declarados desde el principio los puertos de Reservar máquina y Cerrar mes. Gracias a eso él conectó sus dos casos de uso sin tocar Asignar turno, y las funciones de aptitud y las pruebas nos avisaban si alguno rompía el diseño del otro. También aprendí a tomar en cuenta el trabajo de mi compañero: revisé lo que él integró contra el enunciado, ajusté mis secciones a sus decisiones y llegamos juntos a 95 pruebas en verde.

## Integrante 2: Fabián Sánchez Durán

| Fecha | Horas | Actividad | Resultado o artefacto | Decisiones o problemas |
|---|---|---|---|---|
| 2026-11-28 | 3 | Modelé el dominio: objetos de valor de tiempo, errores, asistentes, usuarios, laboratorios, máquinas, turnos, ofertas, reservas, tarifario y cierre | src/compulab/dominio/ | Decimal para horas y dinero; atributos privados con __slots__ e invariantes en el constructor |
| 2026-11-28 | 2 | Diseñé la base de datos en PostgreSQL 14 y la validé en una instancia local | db/schema.sql y sección 10 | Exclusión con btree_gist contra traslapes y trigger que vuelve inmutable el cierre |
| 2026-11-29 | 4 | Programé Reservar máquina (CU-02) y Cerrar mes (CU-03) con una prueba por poscondición y por extensión | src/compulab/aplicacion/reservar_maquina.py, cerrar_mes.py, tests/aplicacion/test_reservar_maquina.py y test_cerrar_mes.py | Las horas sobre el tope son las últimas en orden cronológico; una semana partida usa el tope de la semana completa |
| 2026-11-29 | 2 | Hice los adaptadores: reloj del sistema, exportador CSV para Becas y notificador | src/compulab/infraestructura/ y tests/infraestructura/test_exportador_csv.py | El CSV usa punto y coma y nunca sobrescribe un archivo existente |
| 2026-11-30 | 1 | Creé el repositorio privado, limpié el enunciado y configuré el proyecto Python con pytest | Repositorio proyecto-diseno, docs/enunciado.md y pyproject.toml | Rama main y commits atómicos para que el historial cuente cómo se construyó |
| 2026-11-30 | 1,5 | Integré Asignar turno de Santiago con los mismos puertos y dobles de prueba | tests/dobles.py y .github/workflows/build.yml compartidos por los tres casos de uso | Un solo juego de dobles y un solo build para todo el núcleo |
| 2026-11-30 | 2,5 | Escribí patrones, diseño de BD, UX/UI y trazabilidad, e integré las secciones de Santiago | docs/diseno/09 a 12 y el README del diseño | La trazabilidad apunta a nombres reales de pruebas |
| 2026-11-30 | 3 | Pasé las pantallas a Next.js 16, React 19 y Tailwind CSS 4 | frontend/ con panel, horario, reservas y cierre; ADR-008 actualizado | Las reglas del cliente solo dan retroalimentación; la validación que vale es la del servidor |
| 2026-11-30 | 0,5 | Agregué el build del front end al CI | Job frontend con lint y build en .github/workflows/build.yml; CI en verde | |
| 2026-11-30 | 1,5 | Revisé el documento contra el repositorio y dejé la versión final en el repositorio | docs/entrega/DisenoSoftware_CompuLab.pdf; 95 pruebas y funciones de aptitud en verde | |

**Total de horas:** 21 h (5 h el 28, 6 h el 29 y 10 h el 30 de noviembre)

**Reflexión personal:** Aprendí que es bastante importante tener pruebas de mi parte. Con una prueba por cada poscondición y extensión de Reservar máquina y Cerrar mes pude integrar el trabajo de Santiago, migrar el front end y ajustar reglas sin miedo a romper algo, porque el build me avisaba en segundos. Los casos difíciles del cierre, como la semana partida entre dos meses o el cambio de tarifa a mitad de mes, solo los di por terminados cuando tuvieron su prueba. Mejoraría escribir las pruebas aún más temprano, antes que el código.
