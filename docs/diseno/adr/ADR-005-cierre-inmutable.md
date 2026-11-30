# ADR-005 Cierre mensual como instantánea inmutable

- **Estado:** Aceptada
- **Fecha:** 2026-11-20

## Contexto
Un mes cerrado no se vuelve a calcular ni se corrige; los errores se arreglan por fuera y se deja constancia.

## Decisión
`CierreMensual` es un objeto inmutable (atributos privados, sin métodos que lo cambien) que guarda líneas e incidencias. En la base, `cierre_mensual` tiene llave primaria `(anio, mes)` y un trigger impide `UPDATE` y `DELETE` sobre el cierre y sus líneas. Las correcciones externas se registran en `constancia_cierre`, que solo admite inserciones.

## Consecuencias
- (+) Auditoría simple y confiable.
- (+) Cerrar dos veces es imposible por llave primaria y por la regla `MesYaCerrado`.
- (-) Corregir un error exige un proceso administrativo fuera del sistema, que es lo que pidió la Escuela.
