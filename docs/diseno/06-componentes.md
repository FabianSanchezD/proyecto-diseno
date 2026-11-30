# 6. Componentes

## 6.1 Diagrama de componentes

```mermaid
flowchart TB
    subgraph Presentacion[Presentación]
        ui[Front end PWA]
        rutas[API REST FastAPI]
    end
    subgraph Modulos[Módulos de negocio]
        rec[Reclutamiento<br/>convocatoria, postulación,<br/>entrevista, admisión]
        hor[Horario<br/>turnos, ofertas, marcas]
        res[Reservas<br/>máquinas, reservas]
        pag[Pagos<br/>tarifas, cierre mensual]
    end
    subgraph Transversal
        id[Identidad y autorización]
        noti[Notificaciones]
        prog[Tareas programadas]
        rep[Reportes]
    end
    subgraph Adaptadores
        pg[Repositorios PostgreSQL]
        smtp[Envío SMTP y Web Push]
        oidc[Adaptador OIDC]
        arch[Exportador CSV Becas]
        reloj[Reloj del sistema]
    end

    ui --> rutas
    rutas --> rec & hor & res & pag & rep
    rutas --> id
    rec -->|asistente admitido| hor
    hor -->|turnos vigentes: laboratorio abierto| res
    hor -->|marcas reales| pag
    prog --> hor & res & pag
    rec & hor & res & pag --> noti
    rec & hor & res & pag -.puertos.-> pg
    noti -.puerto.-> smtp
    id -.puerto.-> oidc
    pag -.puerto.-> arch
    prog -.puerto.-> reloj
```

## 6.2 Responsabilidades e interfaces

| Componente | Responsabilidad | Interfaz que ofrece | Interfaces que requiere |
|---|---|---|---|
| Reclutamiento | Convocatoria, postulaciones, entrevistas, admisión con categoría y tope, bajas | `AbrirConvocatoria`, `Postularse`, `RegistrarEntrevista`, `Admitir`, `Rechazar`, `DarDeBaja`, `CorregirTope` | `RepositorioPostulaciones`, `RepositorioAsistentes`, `Notificador` |
| Horario | Turnos con las tres reglas, ofertas de cambio, marcas, no cubiertos | `AsignarTurno`, `OfrecerTurno`, `TomarOferta`, `AprobarCambio`, `MarcarEntrada`, `MarcarSalida`, `TurnosSinCubrir` | `RepositorioTurnos`, `RepositorioAsistentes`, `RepositorioUsuarios`, `Notificador`, `Reloj` |
| Reservas | Reservas con su política, máquinas fuera de servicio | `ReservarMaquina`, `CancelarReserva`, `RegistrarLlegada`, `MarcarFueraDeServicio`, `RegistrarReparacion` | `RepositorioReservas`, `RepositorioLaboratorios`, `RepositorioTurnos` (lectura), `DirectorioInstitucional`, `Notificador`, `Reloj` |
| Pagos | Tarifario versionado y cierre mensual | `CerrarMes`, `RegistrarTarifario` | `RepositorioTurnos` (lectura), `RepositorioAsistentes`, `RepositorioCierres`, `ProveedorDeTarifas`, `ExportadorBecas`, `Notificador`, `Reloj` |
| Identidad | Valida token y resuelve rol y laboratorio | `UsuarioActual` | `DirectorioInstitucional` |
| Notificaciones | Bandeja de salida y envío | `Notificador.notificar` | SMTP, Web Push |
| Tareas programadas | Vencer ofertas, liberar reservas, marcar no cubiertos, cancelar reservas de turnos caídos, cerrar mes | Trabajos idempotentes | `Reloj`, módulos de negocio |
| Reportes | Uso de máquinas y fuera de servicio por laboratorio y semana | `ReporteUsoMaquinas` | Vista materializada en réplica de lectura |

## 6.3 Correspondencia con el código

| Componente | Paquete |
|---|---|
| Dominio común | `src/compulab/dominio/tiempo.py`, `errores.py`, `usuarios.py` |
| Reclutamiento (dominio) | `src/compulab/dominio/asistente.py` |
| Horario | `src/compulab/dominio/turno.py`, `horario.py`, `oferta.py`, `src/compulab/aplicacion/asignar_turno.py` |
| Reservas | `src/compulab/dominio/laboratorio.py`, `reserva.py`, `src/compulab/aplicacion/reservar_maquina.py` |
| Pagos | `src/compulab/dominio/tarifas.py`, `cierre.py`, `src/compulab/aplicacion/cerrar_mes.py` |
| Puertos | `src/compulab/aplicacion/puertos.py` |
| Adaptadores | `src/compulab/infraestructura/` |
| Funciones de aptitud | `aptitud/` |
