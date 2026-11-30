# 9. Patrones

| Patrón | Dónde | Por qué |
|---|---|---|
| Puertos y adaptadores (hexagonal) | `aplicacion/puertos.py` e `infraestructura/` | El dominio y los casos de uso no dependen de PostgreSQL, SMTP ni del reloj; se prueban con dobles |
| Inyección de dependencias por constructor | `AsignarTurno`, `ReservarMaquina`, `CerrarMes` | Las dependencias externas se declaran como `Protocol` y se pasan al construir; nada se busca globalmente |
| Repositorio | `RepositorioTurnos`, `RepositorioReservas`, `RepositorioCierres`, etc. | Colección de agregados sin exponer SQL al dominio |
| Comando / caso de uso (servicio de aplicación) | Una clase por caso de uso con `ejecutar` | Un punto de entrada por intención del usuario; facilita trazabilidad y autorización |
| Objeto de valor | `Franja`, `Semana`, `Periodo`, `BloqueDisponible`, `Marca` | Inmutables, comparables por valor, con sus invariantes |
| Entidad con comportamiento (modelo rico) | `Turno`, `Reserva`, `Asistente`, `Maquina`, `OfertaDeTurno` | Las transiciones viven en la clase y protegen sus invariantes; evita el modelo anémico |
| Agregado | `Turno` con su `Marca`; `CierreMensual` con sus líneas | Límite de consistencia transaccional |
| Servicio de dominio | `ReglasDeAsignacion`, `PoliticaDeReservas`, `CalculadoraDePago` | Reglas que involucran varias entidades y no pertenecen a una sola |
| Especificación (como verificaciones componibles) | `ReglasDeAsignacion.verificar_traslape`, `verificar_tope`, `verificar_disponibilidad` | Cada regla es una función separada que se reutiliza al asignar y al aprobar cambios |
| Estado | Enumeraciones `EstadoTurno`, `EstadoReserva`, `EstadoOferta`, `EstadoAsistente` con métodos que validan la transición | Transiciones explícitas; las inválidas lanzan `EstadoInvalido` |
| Estrategia | `ProveedorDeTarifas` y `CatalogoDeTarifas.vigente_en` | La forma de obtener la tarifa varía (base de datos, prueba, por fecha) sin tocar el cálculo |
| Instantánea inmutable | `CierreMensual` | Un mes cerrado no cambia; auditoría |
| Bandeja de salida (outbox) | Adaptador del `Notificador` en producción | Avisos confiables sin acoplar la transacción al correo |
| Observador (vía eventos y outbox) | Avisos por turno no cubierto, reservas canceladas, horas sin pagar | Quien produce el hecho no conoce a todos los interesados |
| Plantilla de dobles de prueba: Fake, Spy, Stub | `tests/dobles.py` | Pruebas rápidas y deterministas, sin base de datos |
| Función de aptitud | `aptitud/reglas.py` | Mantener las propiedades arquitectónicas en el build |
| Componentes de presentación y contenedores (React) | `frontend/components/ui.tsx` frente a `Horario`, `Reservas`, `Cierre` | Los componentes de presentación (`Tarjeta`, `Aviso`, `Insignia`) no tienen estado; los contenedores manejan el estado del caso de uso |
| Proveedor de contexto (React) | `ProveedorToast` y `useToast` | Notificaciones emergentes disponibles en cualquier pantalla sin pasar props |
| Fachada (en el front end) | `frontend/lib/reglas.ts` | Punto único para las reglas de retroalimentación inmediata |

## Antipatrones evitados

- **Modelo anémico:** ninguna clase con reglas tiene atributos públicos de escritura.
- **Reloj escondido:** el dominio nunca llama `datetime.now()`; lo verifica una función de aptitud.
- **Números mágicos:** `DURACION_MAXIMA`, `HORAS_MAXIMAS_POR_SEMANA`, `TOLERANCIA_DE_LLEGADA`, `ANTICIPACION_DE_VENCIMIENTO` e `INICIO_HORARIO_NOCTURNO` son constantes con nombre.
- **Dinero en punto flotante:** horas y montos son `Decimal` redondeados al céntimo con `ROUND_HALF_UP`.
