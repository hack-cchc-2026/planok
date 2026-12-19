
# Probee: registrar evidencia (auditar)

> Componentes: backend, frontend
> Rama: feature/probee-auditar
> Fecha: 2026-12-19

## Qué necesitamos

Que un auditor registre el avance de una partida desde el celular en 60 segundos o menos: toma de 1 a 3 fotos (o las elige de la galería), indica el resultado y los criterios de calidad, y guarda. El servidor calcula las banderas y la evidencia queda pendiente de revisión. Es la pantalla 2 del documento `probee-mvp.md` (RF-3 a RF-7) y habilita las pruebas T4, T7 y T8.

## Qué se desarrolla

### Backend

- `POST /evidences` (multipart), solo para el rol Auditor (los demás reciben 403). El auditor sale de la cabecera `X-Name`, no del formulario.
  - Campos: `workItemId`, `result`, `criteriaMet` (arreglo JSON), `comment`, `photos` (de 1 a 3 archivos) y `photosMeta` (arreglo JSON alineado por posición con `{ hash, lat, lon, capturedAt }`).
  - Respuesta `201` con la evidencia en estado `pendiente`, con sus fotos y banderas.
- El servidor recalcula el SHA-256 de cada archivo recibido y lo compara con el del cliente. Si difieren, responde `400` (campo `photos`, "La foto se alteró al subirla"). Calcula además la huella perceptual (dHash de 64 bits con Pillow).
- Banderas con las reglas existentes, comparando contra todas las fotos ya guardadas: `foto_repetida` (misma huella SHA-256 o dHash a distancia de Hamming 5 o menos, capturada antes o a la misma hora), `fuera_de_zona`, `foto_antigua` y `sin_ubicacion`. `registeredAt` es la hora real del servidor.
- Validaciones (`400` con `{ error, field }` y mensaje en español): de 1 a 3 fotos; solo JPEG, PNG o WebP verificados abriendo la imagen; tamaño máximo por foto (`MAX_PHOTO_BYTES`); la partida existe; `criteriaMet` solo contiene criterios de esa partida; comentario de hasta 200 caracteres; `photosMeta` coincide en cantidad con las fotos; latitud y longitud válidas o nulas.
- Almacenamiento de fotos en S3 con claves generadas por el servidor (UUID, nunca el nombre del archivo). LocalStack en local (perfil `local` del compose, con el bucket creado al arrancar) y S3 real en producción (`STORAGE_ENDPOINT_URL` vacío y rol de IAM de la instancia).
- `GET /photos/{key}`, sin rol: entrega la imagen desde el almacenamiento. La URL guardada y devuelta usa el prefijo configurable `PHOTO_URL_PREFIX` (por defecto `/api/photos`), que el proxy del frontend reenvía.
- Nuevas variables de entorno: `STORAGE_ENDPOINT_URL`, `STORAGE_BUCKET`, `STORAGE_REGION`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY`, `MAX_PHOTO_BYTES`, `PHOTO_URL_PREFIX`. Nuevas dependencias fijadas: `boto3`, `python-multipart` y `pillow`.

### Frontend

- "Auditar" pasa de "Pronto" a activo en el menú del Auditor y se crea la ruta `/audit`. La modal de cada partida muestra un botón "Auditar" solo para el rol Auditor, que abre `/audit?workItem=<id>`.
- Elegir partida: grilla de tarjetas con toolbar (búsqueda, recinto, filtro por estado y orden). Al tocar una tarjeta se abre una modal con el formulario, la confirmación y las advertencias. Si la partida ya está cumplida, se muestra un aviso ("Esta partida ya está cumplida") y se permite registrar igual.
- Formulario en una sola pantalla:
  - Fotos (de 1 a 3), con dos botones que conviven: **Tomar foto** (`<input type="file" accept="image/*" capture="environment">`) y **Elegir de la galería** (el mismo input sin `capture`). Cada foto tiene miniatura y botón para quitarla.
  - Cada foto se reduce a 1.600 px por el lado largo (JPEG), respetando la orientación del archivo. El SHA-256 se calcula sobre el archivo ya reducido.
  - Hora de captura por foto: `file.lastModified` si es plausible (posterior al año 2000 y no futuro); si no, la hora actual del dispositivo.
  - Ubicación por foto con `navigator.geolocation` (alta precisión, espera máxima de 10 s). Si falla o se niega el permiso, guarda `null`, la foto queda con `sin_ubicacion` y el flujo continúa.
  - Resultado con tres botones grandes (Cumple, Observado, No ejecutado). Al tocar **Cumple** se marcan todos los criterios; el auditor desmarca los que fallan. Comentario opcional de hasta 200 caracteres con contador.
  - Botón Guardar fijo en la parte inferior, deshabilitado mientras falte al menos una foto o el resultado, y con estado de carga.
- Confirmación: "La evidencia quedó pendiente de revisión", con la explicación en español de cada bandera detectada, y las acciones "Registrar otra" y "Ver en el plano".
- Estados de la pantalla: carga, error con reintento (se conservan fotos y datos si falla el envío), y vacío (sin partidas).
- Capa `DataSource`: se agrega `createEvidence` a la versión HTTP. La versión de ejemplo (`memory`) responde con un mensaje claro de que registrar requiere el servidor.
- Tras guardar, el resto de la interfaz se actualiza sin recargar (contador "por revisar", notificaciones, plano, panel y kanban) mediante un contador de versión de datos compartido.
- Todo el texto en español neutro, botones de 48 px o más, texto de 16 px o más en celular.

### Pruebas
- Unitarias del backend: dHash, validación de la carga, orquestación del servicio y permisos por rol.
- Unitarias del frontend: reducción de tamaño, hora de captura plausible, huella SHA-256, reglas del formulario.
- E2E con Playwright (dependencia de desarrollo del frontend) contra el stack real: la cámara se simula con `setInputFiles` y la ubicación con las herramientas de Playwright.

## Criterios de aceptación

### Backend
- [x] `POST /evidences` crea una evidencia `pendiente` con 1 a 3 fotos guardadas en S3 y con sus banderas calculadas en el servidor.
- [x] El servidor ignora cualquier bandera enviada por el cliente.
- [x] Un SHA-256 del cliente distinto del recalculado responde `400` con `field = photos`.
- [x] T7: subir la misma foto en otra partida produce `foto_repetida`; una foto casi idéntica (dHash a distancia de 5 o menos) también.
- [x] T8: `lat` o `lon` nulos se guardan y producen `sin_ubicacion` sin bloquear.
- [x] Una foto con más de 24 horas entre `capturedAt` y el registro produce `foto_antigua`; una foto a más del radio produce `fuera_de_zona`.
- [x] Los roles Revisor y Mandante reciben 403, y sin cabeceras de rol, 401.
- [x] Los casos inválidos (0 o más de 3 fotos, archivo que no es imagen, foto demasiado grande, partida inexistente, criterio ajeno, comentario largo) responden `400` con `{ error, field }` en español.
- [x] `GET /photos/{key}` entrega la imagen y responde 404 si no existe.
- [x] Sin secretos en el código: todo por variables de entorno, y `.env.example` sin comillas.

### Frontend
- [x] T4: un auditor registra una evidencia nueva desde el celular en 60 segundos o menos; queda pendiente y aparece en las notificaciones y en el contador "por revisar".
- [x] Después de elegir la partida, el camino feliz (foto, Cumple, Guardar) toma 3 toques; el máximo es 5.
- [x] Se puede tomar una foto con la cámara o elegirla de la galería, en cualquier combinación, hasta 3.
- [x] T8: al negar el permiso de ubicación se guarda con `sin_ubicacion` y el flujo continúa.
- [x] La confirmación nombra y explica cada bandera detectada.
- [x] Si el envío falla, se muestra el error y se conservan las fotos y los datos.
- [x] El plano, el panel, el kanban y el contador se actualizan sin recargar la página.
- [x] La pantalla funciona desde 360 px, con botones de 48 px o más, y tiene estados de carga, error y vacío.
- [x] Probado en un celular real a través del túnel HTTPS (iPhone con fotos HEIC y Android).

## MVP

Todo lo descrito arriba. No hay una versión reducida: sin captura no hay producto.

## Desarrollo completo

Fuera de este desarrollo (se decide después): lista de "mis evidencias recientes", reintentos sin conexión y edición de una evidencia ya enviada.

## Decisiones
- 2026-12-19 — Cámara y galería conviven en la captura. La galería permite demostrar `foto_antigua` y `foto_repetida` con fotos reales; las banderas y la revisión humana cubren el riesgo.
- 2026-12-19 — La hora de captura es `file.lastModified` cuando es plausible; si no, la hora del dispositivo.
- 2026-12-19 — Las fotos se sirven por `GET /photos/{key}` del backend y no por una URL pública de S3: LocalStack no es alcanzable desde el celular a través del túnel, y evita un bucket público. Las fotos son sintéticas, por eso el endpoint no pide rol.
- 2026-12-19 — La interfaz guía la coherencia entre resultado y criterios (Cumple marca todos); el servidor solo valida que los criterios pertenezcan a la partida.
- 2026-12-19 — Una partida ya cumplida se puede volver a auditar, con aviso. La evidencia nueva queda pendiente y no cambia el avance hasta que se confirme.
- 2026-12-19 — Si el SHA-256 del cliente difiere del recalculado, se rechaza con `400`.
- 2026-12-19 — Playwright como dependencia de desarrollo para automatizar T4, T7 y T8.
- 2026-12-19 — Las pruebas con celular real se hacen con un túnel HTTPS temporal (`cloudflared`) apuntando al frontend; el backend no se expone.

- 2026-12-19 — Auditar abre una modal (bottom sheet en móvil) en lugar de una vista; `/audit?workItem=<id>` la abre directo. Los filtros y la toolbar del plano pasaron a `shared/` para reutilizarlos.
- 2026-12-19 — La modal compartida es un bottom sheet con arrastre y animación de cierre, copiado de pia-jira.
- 2026-12-19 — Se agrega la PWA (manifest, service worker con `skipWaiting: false` y aviso de nueva versión), copiada de pia-jira.
- 2026-12-19 — Plano en móvil: encaja completo en el ancho, zoom de 1 a 6, modo pantalla completa y árbol de planos en un bottom sheet.
- 2026-12-19 — Verificación en celular real (iPhone y Android) por el túnel HTTPS: confirmada por el usuario. Los e2e de Playwright se escribieron antes del cambio a modal y no se volvieron a ejecutar tras él.

## Pendientes
- Coordenadas de la geocerca para probar: temporales (donde se pruebe) y definitivas (centro del auditorio, medidas dentro de él). Hasta tenerlas, las fotos saldrán `fuera_de_zona`.
- Bucket S3 de producción y rol de IAM (no bloquea el desarrollo local).
- Instalar `cloudflared` para el túnel.
