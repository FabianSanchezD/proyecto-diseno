# 7. Clases

Todas las clases con reglas tienen atributos privados (`__slots__` con prefijo `_`), exponen solo lectura por propiedades y verifican sus invariantes en el constructor. El comportamiento vive en la clase dueña del dato (nada de modelo anémico).

## 7.1 Modelo de dominio

```mermaid
classDiagram
    direction LR

    class Franja {
        -datetime _inicio
        -datetime _fin
        +horas() Decimal
        +semana() Semana
        +es_de_un_solo_dia() bool
        +se_traslapa_con(Franja) bool
        +contiene(Franja) bool
    }
    class Semana {
        -date _lunes
        +de(date)$ Semana
        +contiene(date) bool
    }
    class Periodo {
        -int _anio
        -int _mes
        +ya_termino(date) bool
        +rango_de_semanas() tuple
    }

    class Asistente {
        -str _id
        -Categoria _categoria
        -Decimal _tope
        -EstadoAsistente _estado
        +asegurar_activo()
        +disponible_en(Franja) bool
        +corregir_tope(Decimal)
        +renunciar()
        +dar_de_baja()
    }
    class BloqueDisponible {
        -int _dia_semana
        -time _desde
        -time _hasta
        +cubre(Franja) bool
    }
    class Usuario {
        -Rol _rol
        -str _laboratorio_id
        +puede_gestionar_horario(str) bool
    }

    class Turno {
        -str _id
        -str _laboratorio_id
        -Franja _franja
        -str _asistente_id
        -EstadoTurno _estado
        -Marca _marca
        +horas_trabajadas() Decimal
        +lleva_recargo() bool
        +marcar_entrada(datetime)
        +marcar_salida(datetime)
        +cerrar_si_no_se_cubrio(datetime) bool
        +ofrecer()
        +transferir_a(str)
        +quedar_vacante()
    }
    class Marca {
        -datetime _entrada
        -datetime _salida
        +horas() Decimal
    }
    class OfertaDeTurno {
        -EstadoOferta _estado
        -str _tomador_id
        +vence_en() datetime
        +tomar(str, datetime)
        +retirar()
        +aprobar(Asistente, list)
        +rechazar()
        +vencer_si_corresponde(datetime) bool
    }
    class ReglasDeAsignacion {
        <<servicio de dominio>>
        +verificar_asignacion(...)$ bool
        +verificar_cambio(...)$
        +horas_en_semana(...)$ Decimal
    }

    class Laboratorio {
        -str _id
        -str _campus
        -tuple _maquinas
    }
    class Maquina {
        -EstadoMaquina _estado
        +marcar_fuera_de_servicio()
        +marcar_reparada()
    }
    class Reserva {
        -Franja _franja
        -EstadoReserva _estado
        +plazo_de_presentacion() datetime
        +esta_activa(datetime) bool
        +registrar_llegada(datetime)
        +liberar_si_no_se_presento(datetime) bool
        +cancelar(str)
    }
    class PoliticaDeReservas {
        <<servicio de dominio>>
        +verificar(...)$
        +laboratorio_abierto_durante(Franja, list)$ bool
    }

    class Tarifario {
        -date _vigente_desde
        -dict _tarifas
        -Decimal _recargo_porcentaje
        +tarifa_base(Categoria) Decimal
        +tarifa_con_recargo(Categoria) Decimal
    }
    class CatalogoDeTarifas {
        +vigente_en(date) Tarifario
    }
    class CierreMensual {
        -Periodo _periodo
        -tuple _lineas
        -tuple _incidencias
        +total_a_pagar() Decimal
        +filas_para_becas() list
    }
    class LineaDePago
    class Incidencia
    class CalculadoraDePago {
        <<servicio de dominio>>
        +calcular(...)$ tuple
    }

    Asistente "1" *-- "1..*" BloqueDisponible
    Turno "1" *-- "0..1" Marca
    Turno --> Franja
    Turno ..> Asistente : asistente_id
    OfertaDeTurno --> Turno
    ReglasDeAsignacion ..> Asistente
    ReglasDeAsignacion ..> Turno
    Laboratorio "1" o-- "1..*" Maquina : ids
    Reserva --> Franja
    Reserva ..> Maquina : maquina_id
    PoliticaDeReservas ..> Turno
    PoliticaDeReservas ..> Reserva
    CatalogoDeTarifas o-- Tarifario
    CierreMensual *-- LineaDePago
    CierreMensual *-- Incidencia
    CierreMensual --> Periodo
    CalculadoraDePago ..> Tarifario
    CalculadoraDePago ..> Turno
    CalculadoraDePago ..> LineaDePago
```

## 7.2 Invariantes verificadas en el constructor

| Clase | Invariantes |
|---|---|
| `Franja` | `fin > inicio`; ambos son fecha y hora |
| `Semana` | empieza en lunes |
| `Periodo` | mes entre 1 y 12 |
| `BloqueDisponible` | día entre 0 y 6; `hasta > desde` |
| `Asistente` | id, nombre y carné no vacíos; categoría válida; tope mayor que cero; al menos un bloque declarado |
| `Usuario` | un coordinador de laboratorio tiene laboratorio; Soporte no se limita a uno |
| `Laboratorio` | al menos una máquina; identificadores sin repetir |
| `Maquina` | pertenece a un laboratorio |
| `Turno` | un solo día; exactamente un responsable salvo `VACANTE`; en curso o cubierto implica marca |
| `Marca` | salida posterior a la entrada |
| `OfertaDeTurno` | el turno tiene responsable; se ofrece más de 24 h antes |
| `Reserva` | duración máxima de 2 h; estudiante, laboratorio y máquina presentes |
| `Tarifario` | tarifa para cada categoría y mayor que cero; recargo no negativo |
| `CatalogoDeTarifas` | dos tarifarios no empiezan el mismo día |
| `LineaDePago` | horas y monto no negativos, redondeados al céntimo |
| `CierreMensual` | el periodo ya terminó al cerrarse; una sola línea por asistente; inmutable |

## 7.3 Capa de aplicación

```mermaid
classDiagram
    class AsignarTurno {
        +ejecutar(SolicitudAsignarTurno) Turno
    }
    class ReservarMaquina {
        +ejecutar(SolicitudReserva) Reserva
    }
    class CerrarMes {
        +ejecutar(int, int) ResultadoCierre
    }
    class Reloj {
        <<Protocol>>
        +ahora() datetime
    }
    class Notificador {
        <<Protocol>>
        +notificar(str, str, str)
    }
    class DirectorioInstitucional {
        <<Protocol>>
        +es_estudiante_de_la_escuela(str) bool
    }
    class RepositorioTurnos {
        <<Protocol>>
        +guardar(Turno)
        +de_asistente()
        +de_laboratorio()
        +entre()
    }
    class RepositorioReservas {
        <<Protocol>>
    }
    class RepositorioCierres {
        <<Protocol>>
        +existe(Periodo) bool
        +guardar(CierreMensual)
    }
    class ProveedorDeTarifas {
        <<Protocol>>
        +vigente_en(date) Tarifario
    }
    class ExportadorBecas {
        <<Protocol>>
        +exportar(CierreMensual) str
    }
    AsignarTurno --> RepositorioTurnos
    AsignarTurno --> Notificador
    AsignarTurno --> Reloj
    ReservarMaquina --> DirectorioInstitucional
    ReservarMaquina --> RepositorioReservas
    ReservarMaquina --> RepositorioTurnos
    CerrarMes --> RepositorioCierres
    CerrarMes --> ProveedorDeTarifas
    CerrarMes --> ExportadorBecas

    class RelojDelSistema
    class ExportadorBecasCsv
    class NotificadorRegistro
    RelojDelSistema ..|> Reloj
    ExportadorBecasCsv ..|> ExportadorBecas
    NotificadorRegistro ..|> Notificador
```

Todas las dependencias se inyectan por constructor. En las pruebas se reemplazan por dobles (`tests/dobles.py`): `RelojFijo`, `NotificadorEspia`, `ExportadorEspia`, `DirectorioFalso` y repositorios en memoria.
