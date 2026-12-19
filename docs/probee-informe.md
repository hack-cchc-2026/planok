# Probee: informe imprimible

> Componentes: backend, frontend
> Rama: feature/probee-informe
> Fecha: 2026-12-19

## Qué necesitamos

Que el Mandante (y el Revisor) obtenga el avance de la obra en un documento imprimible que cabe en dos páginas A4: el avance real contra el plan, dónde está el atraso y la evidencia que respalda lo cumplido. Es la pantalla 5 del documento `probee-mvp.md` (RF-15 y T10). Se imprime o se guarda como PDF desde el navegador.

## Qué se desarrolla

### Backend

- `GET /report`, para los roles Revisor y Mandante (el Auditor recibe 403; sin cabeceras de rol, 401).
- Entrega todo calculado con las reglas existentes (RN-1 a RN-9) y los mismos servicios del panel. No agrega lógica de estado nueva.
- Contenido de la respuesta:
  - Proyecto y fecha simulada del informe, y el nombre de quien lo consulta (`X-Name`).
  - Avance plan y real, desviación en puntos y en días.
  - Curva de avance (puntos por día).
  - Avance por recinto con su semáforo.
  - Conteo de partidas por estado.
  - Partidas atrasadas con sus días de atraso.
  - Hallazgos: evidencias con advertencias (con su explicación) y partidas observadas.
  - Evidencia de respaldo: partidas cumplidas con su foto, revisor y fecha de verificación, ordenadas de la más reciente a la más antigua.
- Sin variables de entorno ni dependencias nuevas.

### Frontend

- "Informe" pasa de "Pronto" a activo en el menú del Mandante y se agrega al del Revisor; se crea la ruta `/report`. El Auditor no la ve y, si entra por la URL, ve un aviso.
- El informe se ve en pantalla con la misma información que saldrá impresa y un botón **Imprimir** que abre el diálogo del navegador (permite "Guardar como PDF").
- Página 1 (resumen): encabezado con proyecto, fecha y quién lo generó; avance plan contra real con la desviación; curva de avance; avance por recinto con su semáforo; partidas por estado.
- Página 2 (respaldo): partidas atrasadas; hallazgos; evidencia de respaldo. Las 4 partidas cumplidas más recientes llevan una miniatura de su foto; las demás van en una lista con revisor y fecha. Pie con la nota de que el informe se calculó con los datos al momento de generarlo.
- Estilos de impresión: tamaño A4, sin menú lateral, barra superior ni navegación inferior, márgenes fijos, saltos de página controlados entre la página 1 y la 2, y colores que se conservan al imprimir.
- Estados de la pantalla: carga, error con reintento y vacío.
- Capa `DataSource`: `getReport` en la versión HTTP y en la de ejemplo (con fixture).
- Todo el texto en español neutro. En pantalla funciona desde 360 px, con el botón de 48 px o más.

### Pruebas

- Backend: unitarias del armado del informe y de los routers (permisos por rol), e integración contra Postgres real con la semilla (T1: plan 59 %, real 27 %, desviación de −32 puntos y 1,2 días).
- Frontend: unitarias de los formateos y del orden de la evidencia de respaldo; e2e con Playwright que genera el PDF con Chrome y comprueba que tiene como máximo dos páginas en A4 (T10).

## Criterios de aceptación

### Backend
- [ ] `GET /report` devuelve avance plan y real, desviación, curva, avance por recinto, partidas por estado, atrasadas, hallazgos y evidencia de respaldo.
- [ ] Con la semilla, el informe da plan 59 %, real 27 % y desviación de −32 puntos y 1,2 días (T1).
- [ ] Las partidas atrasadas coinciden con las del panel y llevan sus días de atraso.
- [ ] La evidencia de respaldo trae solo partidas cumplidas, con revisor y fecha de verificación, de la más reciente a la más antigua.
- [ ] El Auditor recibe 403 y sin cabeceras de rol, 401.

### Frontend
- [ ] El Mandante y el Revisor ven "Informe" activo y entran a `/report`; el Auditor no.
- [ ] La página 1 muestra avance plan contra real, curva, avance por recinto y partidas por estado.
- [ ] La página 2 muestra atrasadas, hallazgos y evidencia de respaldo, con miniatura en las 4 partidas más recientes.
- [ ] Al imprimir, el informe sale en A4, sin menú ni barras, y cabe en dos páginas (T10).
- [ ] El botón Imprimir abre el diálogo del navegador y se puede guardar como PDF.
- [ ] La pantalla tiene estados de carga, error y vacío, y funciona desde 360 px.
- [ ] Probado en un celular real a través del túnel HTTPS.

## MVP

Todo lo descrito arriba.

## Desarrollo completo

Fuera de este desarrollo (se decide después): descarga de PDF generado en el servidor, informes de fechas anteriores, envío por correo y logotipo del cliente.

## Decisiones
- 2026-12-19 — Contenido del informe: resumen en la página 1 y respaldo en la página 2, como se describe arriba.
- 2026-12-19 — Miniaturas de foto solo en las 4 partidas cumplidas más recientes para cumplir el límite de dos páginas; las demás van en lista.
- 2026-12-19 — El Auditor no tiene acceso al informe.
- 2026-12-19 — El PDF sale de imprimir en el navegador. Si más adelante se necesita una descarga generada por el servidor, se decide en otro desarrollo.
- 2026-12-19 — T10 se automatiza con un e2e que genera el PDF con Chrome y cuenta las páginas. Se escribe y se ejecuta cuando el reset de demo esté disponible.

## Pendientes
- Ninguno que bloquee el desarrollo.
