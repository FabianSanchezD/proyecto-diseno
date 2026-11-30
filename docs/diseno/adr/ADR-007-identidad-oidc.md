# ADR-007 Autenticación delegada al directorio institucional vía Keycloak

- **Estado:** Aceptada
- **Fecha:** 2026-11-22

## Contexto
El directorio del Centro de Cómputo dice quién es quién. CompuLab no debe guardar contraseñas, y la carga de matrícula sobre el directorio no debe tumbar el sistema.

## Decisión
Keycloak federa el directorio LDAP y emite tokens OIDC. La API valida los tokens localmente con la llave pública, sin llamar al directorio en cada petición. Los roles de CompuLab (Soporte, coordinador de laboratorio, asistente, estudiante) se guardan en la base propia y se asocian al identificador institucional.

## Consecuencias
- (+) Inicio de sesión institucional y sin contraseñas propias.
- (+) Si el directorio está lento, las sesiones vigentes siguen funcionando.
- (-) Un contenedor más que operar.
