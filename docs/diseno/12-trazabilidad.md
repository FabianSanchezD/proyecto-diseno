# 12. Trazabilidad

## 12.1 Requerimiento, caso de uso, diseño, código, prueba y pantalla

| Req. | Caso de uso | Clases y componentes | Prueba | Pantalla | ADR / QA |
|---|---|---|---|---|---|
| RF-07 | CU-01 | `AsignarTurno`, `ReglasDeAsignacion`, `Turno`, `Asistente`, `Franja` | `tests/aplicacion/test_asignar_turno.py` | `horario.html` | ADR-003, QA-04 |
| RF-08 | CU-01 (E1) | `Usuario.puede_gestionar_horario` | `test_e1_*` de CU-01 | `horario.html` (selector Ver como) | QA-08 |
| RF-09, RF-10, RF-11 | CU-08, CU-09, CU-10 | `OfertaDeTurno`, `ReglasDeAsignacion.verificar_cambio` | `tests/dominio/test_comportamiento.py` (ofertas) | Diseñado | |
| RF-12, RF-13 | CU-11, CU-16 | `Turno.marcar_entrada`, `marcar_salida`, `cerrar_si_no_se_cubrio`, `Marca` | `test_marcas_*`, `test_turno_que_termina_sin_entrada_*` | `index.html` (Marcar entrada) | QA-09, QA-13 |
| RF-06 | CU-07 | `Asistente.dar_de_baja`, `Turno.quedar_vacante` | `test_baja_del_asistente_deja_el_turno_vacante` | `horario.html` (Requiere atención) | |
| RF-14 | CU-13 | Consulta en `RepositorioTurnos` | Diseñado | `horario.html` (Requiere atención) | |
| RF-15 | CU-02 | `ReservarMaquina`, `PoliticaDeReservas`, `Reserva`, `Maquina` | `tests/aplicacion/test_reservar_maquina.py` | `reservas.html` | ADR-003, QA-01 |
| RF-16 | CU-02 (P3), CU-16 | `Reserva.liberar_si_no_se_presento` | `test_p3_si_no_llega_*` | `reservas.html` (hora límite) | |
| RF-18 | CU-12 | `Maquina.marcar_fuera_de_servicio`, `Reserva.cancelar` | `test_maquina_fuera_de_servicio_cancela_*` | Diseñado | |
| RF-19 | CU-14 | Vista `uso_maquinas_semanal` | Diseñado | Diseñado | QA-01 |
| RF-20 | CU-03 | `CerrarMes`, `CalculadoraDePago`, `Tarifario` | `tests/aplicacion/test_cerrar_mes.py` | `cierre.html` | QA-06 |
| RF-21 | CU-03 (P5) | `CierreMensual.filas_para_becas`, `ExportadorBecasCsv` | `test_p5_*`, `tests/infraestructura/test_exportador_csv.py` | `cierre.html` (Descargar) | |
| RF-22 | CU-03 (E2) | `CierreMensual` inmutable, trigger en BD | `test_e2_un_mes_cerrado_*`, `test_p1_*` | `cierre.html` (confirmación) | ADR-005, QA-07 |
| RF-23 | CU-15 | `Tarifario`, `CatalogoDeTarifas`, `ProveedorDeTarifas` | `test_e7_cada_turno_usa_la_tarifa_vigente_en_su_fecha` | `cierre.html` (Tarifas vigentes) | ADR-004, QA-05 |
| Arquitectura | | `aptitud/reglas.py` | `tests/aptitud/test_funciones_de_aptitud.py` | | ADR-009, QA-12 |

## 12.2 Contratos: poscondiciones y extensiones contra pruebas

### CU-01 Asignar turno

| Elemento | Prueba |
|---|---|
| P1 Turno creado con laboratorio, franja y asistente | `test_p1_crea_un_turno_con_laboratorio_franja_y_asistente` |
| P2 Estado `ASIGNADO` | `test_p2_el_turno_queda_asignado` |
| P3 Horas de la semana suben sin pasar el tope | `test_p3_las_horas_de_la_semana_suben_sin_pasar_el_tope` |
| P4 Registro de aceptación fuera de disponibilidad | `test_p4_un_turno_dentro_de_la_disponibilidad_no_queda_marcado`, `test_e8_y_p4_fuera_de_disponibilidad_con_aceptacion_queda_registrado` |
| P5 Notificación al asistente | `test_p5_se_notifica_al_asistente` |
| E1 Sin permiso | `test_e1_un_coordinador_no_toca_el_horario_de_otro_laboratorio`, `test_e1_el_coordinador_de_soporte_asigna_en_cualquier_laboratorio` |
| E2 Franja inválida | `test_e2_franja_invalida` (fin antes del inicio, cruza la medianoche) |
| E3 En el pasado | `test_e3_no_se_asigna_en_el_pasado` |
| E4 Asistente inactivo | `test_e4_asistente_inactivo` |
| E5 Traslape | `test_e5_traslape_en_el_mismo_laboratorio`, `test_e5_traslape_en_otro_laboratorio_y_otro_campus`, `test_e5_turnos_consecutivos_no_se_traslapan` |
| E6 Tope semanal | `test_e6_tope_semanal_excedido`, `test_e6_llegar_exactamente_al_tope_se_permite` |
| E7 Fuera de disponibilidad sin aceptación | `test_e7_fuera_de_disponibilidad_sin_aceptacion` |
| E8 Fuera de disponibilidad con aceptación | `test_e8_y_p4_fuera_de_disponibilidad_con_aceptacion_queda_registrado` |

### CU-02 Reservar máquina

| Elemento | Prueba |
|---|---|
| P1 Reserva `ACTIVA` creada | `test_p1_crea_una_reserva_activa` |
| P2 Máquina ocupada en la franja | `test_p2_la_maquina_queda_ocupada_en_esa_franja` |
| P3 Liberación a los 15 minutos | `test_p3_si_no_llega_en_quince_minutos_la_maquina_se_libera` |
| P4 Horas semanales suben | `test_p4_las_horas_reservadas_de_la_semana_suben` |
| P5 Confirmación al estudiante | `test_p5_se_notifica_la_confirmacion_al_estudiante` |
| E1 No es estudiante | `test_e1_quien_no_es_estudiante_de_la_escuela_no_reserva` |
| E2 Más de 2 h | `test_e2_una_reserva_no_pasa_de_dos_horas` |
| E3 En el pasado | `test_e3_no_se_reserva_en_el_pasado` |
| E4 Laboratorio cerrado | `test_e4_laboratorio_cerrado_sin_turno`, `test_e4_laboratorio_cerrado_si_el_turno_no_se_cubrio`, `test_e4_franja_que_se_sale_del_turno`, `test_e4_dos_turnos_seguidos_cubren_la_franja` |
| E5 Fuera de servicio | `test_e5_maquina_fuera_de_servicio` |
| E6 Máquina ocupada | `test_e6_maquina_ya_reservada_por_otro` |
| E7 Reserva activa existente | `test_e7_el_estudiante_ya_tiene_una_reserva_activa` |
| E8 Más de 6 h por semana | `test_e8_no_se_acumulan_mas_de_seis_horas_en_la_semana`, `test_e8_llegar_exactamente_a_seis_horas_se_permite` |

### CU-03 Cerrar mes

| Elemento | Prueba |
|---|---|
| P1 Cierre registrado e inmutable | `test_p1_queda_registrado_un_cierre_inmutable_del_periodo` |
| P2 Una línea por asistente con horas reales | `test_p2_una_linea_por_asistente_con_horas_reales_de_sus_marcas` |
| P3 Recargo nocturno y fin de semana | `test_p3_nocturnas_y_fin_de_semana_con_recargo` |
| P4 Horas sobre el tope sin pagar | `test_p4_horas_sobre_el_tope_quedan_registradas_y_sin_pagar` |
| P5 Archivo para Becas | `test_p5_se_genera_el_archivo_para_becas_con_una_fila_por_linea` |
| P6 Aviso al coordinador de Soporte | `test_p6_se_avisa_al_coordinador_de_soporte_si_hay_horas_sin_pagar`, `test_p6_sin_incidencias_no_se_molesta_al_coordinador` |
| E1 Mes no terminado | `test_e1_no_se_cierra_un_mes_que_no_ha_terminado` |
| E2 Mes ya cerrado | `test_e2_un_mes_cerrado_no_se_vuelve_a_calcular` |
| E3 Sin tarifario | `test_e3_sin_tarifario_vigente_no_se_cierra` |
| E4 Entrada sin salida | `test_e4_entrada_sin_salida_no_se_paga_y_queda_como_incidencia` |
| E5 Turno no cubierto | `test_e5_un_turno_no_cubierto_no_genera_pago` |
| E6 Semana partida | `test_e6_semana_partida_entre_dos_meses_usa_el_tope_de_la_semana_completa` |
| E7 Cambio de tarifa a mitad de mes | `test_e7_cada_turno_usa_la_tarifa_vigente_en_su_fecha` |

## 12.3 Funciones de aptitud

| Función | Prueba que pasa con el código real | Prueba con violación plantada |
|---|---|---|
| Regla de dependencias entre capas | `test_el_codigo_real_respeta_la_regla_de_dependencias` | `test_detecta_dominio_que_importa_infraestructura`, `test_detecta_aplicacion_que_importa_infraestructura_con_import_relativo` |
| Dominio sin entrada y salida | `test_el_dominio_real_no_hace_entrada_y_salida` | `test_detecta_entrada_y_salida_plantada_en_el_dominio` (reloj, sistema operativo, base de datos, archivo) |
| Build | `test_el_build_pasa_con_el_codigo_real` | `test_el_build_falla_con_una_violacion` |
