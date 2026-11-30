# 13. Evaluación grupal

## 13.1 Integrantes

| # | Nombre | Carné | Rol principal en el proyecto |
|---|---|---|---|
| 1 | Santiago Villarreal Arley | 2025120897 | Núcleo de Asignar turno, funciones de aptitud y secciones de requerimientos a comportamiento |
| 2 | Fabián Sánchez Durán | 2025064258 | Integración del repositorio, Reservar máquina y Cerrar mes, adaptadores, base de datos, front end en Next.js y secciones de patrones a trazabilidad |

## 13.2 Distribución del trabajo

| Entregable | Responsable principal | Apoyo |
|---|---|---|
| Requerimientos y casos de uso | Santiago Villarreal | Fabián Sánchez |
| Atributos de calidad y restricciones | Santiago Villarreal | Fabián Sánchez |
| Arquitectura y ADR | Santiago Villarreal | Fabián Sánchez |
| Componentes, clases y comportamiento | Santiago Villarreal | Fabián Sánchez |
| Patrones y trazabilidad | Fabián Sánchez | Santiago Villarreal |
| Diseño de base de datos | Fabián Sánchez | Santiago Villarreal |
| UX/UI y pantallas | Fabián Sánchez | Santiago Villarreal |
| Dominio y casos de uso ejecutables | Fabián Sánchez | Santiago Villarreal |
| Pruebas y funciones de aptitud | Santiago Villarreal | Fabián Sánchez |

## 13.3 Coevaluación

Escala de 1 (muy por debajo de lo esperado) a 5 (excelente). Cada integrante evalúa al otro y se autoevalúa.

| Criterio | Integrante 1 | Integrante 2 |
|---|---|---|
| Cumplió sus tareas a tiempo | 5 | 5 |
| Calidad técnica de su aporte | 5 | 5 |
| Comunicación y disponibilidad | 5 | 5 |
| Colaboración y apoyo a los demás | 5 | 5 |
| Participación en decisiones de diseño | 5 | 5 |
| **Promedio** | 5,0 | 5,0 |

## 13.4 Reflexión del equipo

- **Qué funcionó bien:** Dividir el trabajo por casos de uso con los puertos y los dobles de prueba definidos desde el inicio. Cada uno avanzó por su lado y la integración fue directa porque las interfaces ya estaban acordadas.
- **Qué fue difícil:** Las reglas del cierre de mes: semanas partidas entre dos meses, horas sobre el tope que se registran sin pagar y tarifas que cambian a mitad de mes. También coordinar todo el trabajo en pocos días.
- **Qué haríamos distinto:** Empezaríamos antes y acordaríamos desde el primer día la estructura del repositorio y los nombres de los archivos, para no tener que mover cosas al integrar.
- **Decisión de diseño de la que estamos más satisfechos:** La arquitectura hexagonal con funciones de aptitud en el build. El dominio quedó sin dependencias externas, las 95 pruebas corren en menos de un segundo y el build falla si alguien rompe la regla de capas o mete el reloj en el dominio.
