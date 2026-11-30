# CompuLab: front end

Next.js (App Router) con React, TypeScript y Tailwind CSS. Usa datos de demostración (`lib/datos.ts`); no se conecta a la base de datos.

```bash
npm install
npm run dev      # http://localhost:3000
npm run build    # compilación de producción
npm run lint
```

| Ruta | Pantalla | Caso de uso |
|---|---|---|
| `/` | Panel de Soporte | Visión general y marca de entrada |
| `/horario` | Horario del laboratorio | CU-01 Asignar turno |
| `/reservas` | Reservar máquina | CU-02 Reservar máquina |
| `/cierre` | Cierre de mes | CU-03 Cerrar mes |

`lib/reglas.ts` replica las reglas del dominio solo para dar retroalimentación inmediata; la validación que vale es la del servidor (`src/compulab/dominio`).
