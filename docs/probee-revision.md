# Probee: revisión de evidencia

> Componentes: backend, frontend
> Rama: feature/probee-revision
> Fecha: 2026-12-19

## Qué necesitamos

Que el Revisor confirme o rechace las evidencias que registran los auditores, viendo la foto, la distancia al centro de la obra y las advertencias que calculó el servidor. Es la pantalla 4 del documento `probee-mvp.md` (RF-12 a RF-14) y la que cambia el estado real de las partidas: una evidencia confirmada con resultado Cumple vuelve verde la partida en el plano, el panel y el kanban.

## Qué se desarrolla

### Backend

- `PATCH /evidences/{id}`, solo para el rol Revisor (Auditor y Mandante reciben 403; sin cabeceras de rol, 401). El revisor sale de la cabecera `X-Name`.
  - Cuerpo: `{ status, rejectionReason? }`, con `status` igual a `verificada`, `rechazada` o `pendiente`.
  - `verificada`: guarda `reviewedBy` y `reviewedAt` (fecha de trabajo del proyecto con la hora real del servidor, según la decisión del 18 dic; antes `simulatedToday`) y limpia `rejectionReason`.
  - `rechazada`: exige `rejectionReason` con texto (se recorta; de 1 a 200 caracteres). Sin motivo responde `400` con `{ error, field: "rejectionReason" }` en español y no cambia nada (T6).
  - `pendiente` (reabrir): vuelve la evidencia a revisión y limpia `reviewedBy`, `reviewedAt` y `rejectionReason`.
  - Se puede pasar de cualquier estado a otro distinto. Pedir el estado que ya tiene responde `409` con mensaje en español.
  - Evidencia inexistente: `404`. Estado inválido: `400`.
  - Las banderas no se modifican: las calculó el servidor al registrar.
- El estado de la partida se recalcula con las reglas existentes (RN-1 a RN-5) a partir de las evidencias vigentes. No hay lógica nueva de estado.
- Sin variables de entorno ni dependencias nuevas.

### Frontend

- "Revisión" pasa de "Pronto" a activo en el menú del Revisor y se crea la ruta `/review`. Solo el rol Revisor entra; los demás ven un aviso.
- Pantalla con la misma estructura que Auditar: toolbar (búsqueda, recinto, filtro y orden) y grilla de tarjetas.
  - Filtro por estado de la evidencia: Por revisar (por defecto), Verificada y Rechazada.
  - Orden por defecto: primero las que tienen advertencias y después las demás, de la más antigua a la más reciente.
  - Cada tarjeta muestra partida, recinto, auditor, hora de registro, resultado, banderas y la primera foto.
- Modal de revisión (bottom sheet en móvil):
  - Fotos con visor ampliable al tocarlas, distancia al centro de la obra por foto, banderas con su explicación, criterios cumplidos, comentario y quién registró.
  - Evidencia pendiente: botones **Confirmar** y **Rechazar**. Si tiene advertencias, Confirmar pide una segunda confirmación que las nombra. Rechazar pide el motivo (obligatorio, contador de 200).
  - Evidencia ya revisada: muestra quién la revisó, cuándo y el motivo si fue rechazada, con las acciones **Reabrir** y la de cambiar la decisión.
- Estados de la pantalla: carga, error con reintento (se conservan los datos escritos si falla el envío) y vacío ("No hay evidencias por revisar").
- Al decidir, el plano, el panel, el kanban, las notificaciones y el contador "por revisar" se actualizan sin recargar, con el mecanismo existente.
- Capa `DataSource`: `reviewEvidence` en la versión HTTP; la de ejemplo (`memory`) responde con un mensaje claro de que revisar requiere el servidor.
- Todo el texto en español neutro, botones de 48 px o más, desde 360 px.

### Pruebas

- Backend: unitarias de la regla de transiciones y del servicio, de los routers (permisos por rol, 400, 404, 409) e integración contra Postgres real que confirme el recálculo del estado de la partida.
- Frontend: unitarias de las reglas del formulario de rechazo y de la ordenación; e2e con Playwright contra el stack real: confirmar cambia el estado de la partida, rechazar sin motivo no procede (T6) y una evidencia con advertencias exige la segunda confirmación.

## Criterios de aceptación

### Backend
- [x] Confirmar deja la evidencia `verificada` con `reviewedBy` (de `X-Name`) y `reviewedAt` con la fecha simulada y la hora real.
- [x] T6: rechazar sin motivo, o con motivo vacío, responde `400` con `field = rejectionReason` en español y no cambia nada.
- [x] Rechazar con motivo deja la evidencia `rechazada` y guarda el motivo.
- [x] Reabrir vuelve la evidencia a `pendiente` y limpia los datos de revisión.
- [x] Se puede pasar de `verificada` a `rechazada` y al revés, y pedir el estado actual responde `409`.
- [x] El estado de la partida cambia al confirmar o reabrir (una evidencia vigente Cumple verificada la deja `cumplida`; al reabrir vuelve a `en_revision`).
- [x] Mandante y Auditor reciben 403; sin cabeceras, 401; id inexistente, 404; estado inválido, 400.
- [x] Las banderas de la evidencia no cambian al revisar.

### Frontend
- [x] El Revisor ve "Revisión" activo y entra a `/review`; los otros roles no.
- [x] La grilla muestra por defecto las evidencias por revisar, con las que tienen advertencias primero.
- [x] La modal muestra fotos ampliables, distancia, banderas explicadas, criterios, comentario y auditor.
- [x] Confirmar una evidencia con advertencias exige una segunda confirmación que las nombra.
- [x] Rechazar exige el motivo; sin motivo no se puede enviar.
- [x] Se puede reabrir una evidencia revisada y cambiar la decisión.
- [x] Si el envío falla, se muestra el error y se conserva lo escrito.
- [x] El plano, el panel, el kanban y el contador "por revisar" se actualizan sin recargar.
- [x] La pantalla funciona desde 360 px, con botones de 48 px o más, y tiene estados de carga, error y vacío.
- [x] Probado en un celular real a través del túnel HTTPS.

## MVP

Todo lo descrito arriba. Sin revisión el avance real no cambia.

## Desarrollo completo

Fuera de este desarrollo (se decide después): historial de cambios de decisión por evidencia, revisión por lotes y notificación al auditor cuando se rechaza su evidencia.

## Decisiones
- 2026-12-19 — La pantalla usa grilla de tarjetas con modal, igual que Auditar.
- 2026-12-19 — Las fotos se amplían al tocarlas en un visor.
- 2026-12-19 — Orden por defecto: primero las evidencias con advertencias, luego por antigüedad.
- 2026-12-19 — Las decisiones son reversibles: se puede reabrir una evidencia revisada o cambiar de verificada a rechazada y al revés. Solo se guarda la última decisión, sin historial.
- 2026-12-19 — El auditor ve el motivo del rechazo en el detalle de la partida, que ya lo muestra.
- 2026-12-19 — Un cambio a un estado igual al actual responde `409` en lugar de ignorarse, para no ocultar errores del cliente.

- 2026-12-19 — Verificado por el usuario en celular real por el túnel HTTPS. Los e2e de Playwright de revisión están escritos y no se ejecutaron contra el stack público (reset de demo desactivado); se corren al reactivar el reset.

## Pendientes
- Ninguno que bloquee el desarrollo.
