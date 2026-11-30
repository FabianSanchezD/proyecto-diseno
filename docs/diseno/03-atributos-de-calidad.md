# 3. Atributos de calidad

Se priorizan con el método de árbol de utilidad (importancia para el negocio, dificultad técnica: A alta, M media, B baja).

| Id | Atributo | Escenario (fuente, estímulo, artefacto, ambiente, respuesta, medida) | Prioridad |
|---|---|---|---|
| QA-01 | Rendimiento | 300 estudiantes consultan disponibilidad y reservan en la semana de finales (estímulo) sobre la API de reservas (artefacto) en carga pico (ambiente); el sistema responde (respuesta) con p95 menor a 500 ms y p99 menor a 1 s (medida) | (A, M) |
| QA-02 | Disponibilidad | Falla un nodo de la API o la base primaria durante el semestre; el sistema sigue atendiendo con conmutación automática en menos de 30 s; disponibilidad mensual de 99,5 % en horario de laboratorio (7:00 a 22:00) | (A, A) |
| QA-03 | Aislamiento de carga | Durante matrícula la infraestructura del TEC recibe carga masiva de otros sistemas; CompuLab mantiene QA-01 porque corre en contenedores con recursos reservados y su propia base, sin depender en línea de sistemas de matrícula | (A, M) |
| QA-04 | Integridad | Dos coordinadores asignan al mismo asistente en franjas traslapadas al mismo tiempo; solo una asignación se confirma; 0 traslapes persistidos (restricción de exclusión en PostgreSQL) | (A, M) |
| QA-05 | Modificabilidad | Soporte cambia tarifas o recargo con un día de aviso; el cambio se hace registrando un tarifario nuevo, sin desplegar código, en menos de 5 minutos | (A, B) |
| QA-06 | Exactitud del pago | Se cierra un mes con semanas partidas, tarifas cambiadas y horas sobre el tope; el monto coincide al céntimo con el cálculo manual; 100 % de las poscondiciones cubiertas por pruebas | (A, M) |
| QA-07 | Auditabilidad | Un asistente reclama su pago meses después; se reconstruye qué marcas, tarifario y tope se usaron, porque el cierre es inmutable y guarda el detalle | (M, B) |
| QA-08 | Seguridad | Un coordinador de laboratorio intenta modificar otro laboratorio; la operación se rechaza en el servidor y queda en la bitácora; autenticación delegada al directorio institucional | (A, B) |
| QA-09 | Usabilidad | Un asistente marca entrada de pie en la puerta con el celular; lo logra en menos de 10 s y con un solo toque tras abrir la app | (M, B) |
| QA-10 | Usabilidad | Un coordinador nuevo arma un turno sin capacitación; el sistema le explica antes de enviar cuál regla falla y por qué | (M, B) |
| QA-11 | Testabilidad | Un desarrollador cambia una regla de dominio; las pruebas de dominio y casos de uso corren en menos de 5 s sin base de datos | (M, B) |
| QA-12 | Mantenibilidad | Alguien importa infraestructura desde el dominio; el build falla por una función de aptitud | (M, B) |
| QA-13 | Oportunidad de avisos | Un turno termina sin marca de entrada; el coordinador recibe el aviso en menos de 5 minutos | (M, M) |

## Tácticas por atributo

| Atributo | Tácticas |
|---|---|
| Rendimiento | Índices sobre `(laboratorio_id, inicio)`, `(asistente_id, inicio)`; consultas acotadas a la semana; vista materializada para reportes; caché HTTP corta para la disponibilidad pública |
| Disponibilidad | API sin estado con 2 o más réplicas detrás de HAProxy; PostgreSQL 14 con réplica en streaming y Patroni para conmutación; verificaciones de salud; tareas programadas idempotentes con bloqueo consultivo |
| Aislamiento | Contenedores con límites y reservas de CPU y memoria; base propia; integración con directorio por OIDC con caché de sesión, sin consultas síncronas por cada petición |
| Integridad | Restricciones `EXCLUDE USING gist` para traslapes de turnos y reservas; transacciones `SERIALIZABLE` para tope y cuota; invariantes en constructores |
| Modificabilidad | Tarifario como dato versionado por vigencia (ADR-004); arquitectura hexagonal (ADR-001) |
| Auditabilidad | Cierre como instantánea inmutable con trigger que prohíbe `UPDATE` y `DELETE` (ADR-005); bitácora de auditoría |
| Seguridad | OIDC con Keycloak federado al directorio (ADR-007); autorización por rol y laboratorio en la capa de aplicación |
| Testabilidad y mantenibilidad | Puertos como `Protocol` inyectados; dobles de prueba; funciones de aptitud en el build (ADR-009) |
