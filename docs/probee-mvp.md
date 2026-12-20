# Probee (Visado): MVP caso auditorio

> Componentes: backend, frontend
> Rama: feature/probee-base (primer desarrollo; ver "Desarrollos")
> Fecha: 2026-12-18

## Qué necesitamos

Verificar el avance de una obra con fotos geolocalizadas tomadas por cualquier auditor, medir la desviación contra la planificación y dejar la decisión final en una persona. Se construye para el Hack CChC 2026 y se prueba con un auditorio como obra simulada (cinco recintos, 15 partidas).

Principios:
- La interfaz navega con datos de ejemplo antes de conectar el backend (capa `DataSource`).
- Las reglas y los cálculos son código determinista. Ningún modelo decide un resultado.
- Cada resultado muestra su evidencia: foto, hora, ubicación y auditor.
- Una persona confirma o rechaza cada evidencia dudosa.
- Todo el texto en español neutro simple, sin jerga ni siglas, con una acción principal por pantalla.

Fuera del MVP: login real, varios proyectos, modo sin conexión, notificaciones, lectura automática de planos y verificación por visión por computador (extras opcionales al final).

## Qué se desarrolla

### Backend

- API FastAPI (`/api/v1`), Postgres con migraciones Alembic, almacenamiento de fotos en S3 (LocalStack en local).
- Reglas y cálculos como helpers puros (RN-1 a RN-9), con el "ahora" inyectado como parámetro. Pruebas pytest T1, T2, T3 y T9.
- Datos semilla (15 partidas, 5 zonas, 7 evidencias) cargados por script y migración. Fuente de verdad de la semilla.
- Endpoints: `GET /proyecto`, `GET /evidencias` (filtros `estado`, `partidaId`), `POST /evidencias` (multipart), `PATCH /evidencias/{id}`, `GET /panel`, `GET /informe`, `POST /seed/reset` (solo con `ENABLE_DEMO_RESET=true`).
- Roles sin login: el frontend envía rol y nombre en headers y el backend responde 403 a las acciones que no corresponden (el Mandante es solo lectura, solo el Revisor confirma o rechaza). Se ajusta al login más adelante.
- Errores `400` con `{ error, campo }` y mensaje en español. Las banderas se calculan siempre en el servidor.

### Frontend

- Next.js, mobile first desde 360 px. Los route handlers hacen de proxy al backend.
- Capa `DataSource` con dos versiones: datos semilla en memoria y llamadas al backend.
- Selector de rol y nombre al abrir (Auditor, Revisor, Mandante). Auditor: Plano y Auditar. Revisor: Revisión y Panel. Mandante: Panel e Informe, solo lectura.
- Cinco pantallas: Plano, Auditar, Panel, Revisión e Informe imprimible.
- Captura con `<input type="file" accept="image/*" capture="environment">` (1 a 3 fotos), reducción a 1.600 px por el lado largo, SHA-256 con Web Crypto sobre el archivo ya reducido, ubicación por foto con `navigator.geolocation` (espera máxima de 10 s).

### Infraestructura (EC2)

- Los dos repos se instalan en la instancia EC2 y cada uno se levanta con su propio `docker-compose.yml` y `./scripts/docker-up.sh`. No hay un compose adicional.
- Perfiles de Compose, activados con `COMPOSE_PROFILES` en el `.env`:
  - `local`: levanta LocalStack (S3 de desarrollo). No se usa en producción.
  - `prod`: levanta Caddy como proxy inverso con HTTPS automático. No se usa en local.
- En producción las fotos van a un bucket S3 real: `STORAGE_ENDPOINT_URL` queda vacío y el acceso se da por rol de IAM de la instancia, sin llaves en el `.env`. El backend no depende de LocalStack para arrancar (`depends_on` con `required: false`).
- Caddy vive en el compose del backend (que crea la red `probee-network`), publica solo los puertos 80 y 443 y apunta únicamente al frontend. Backend, Postgres y el resto no se publican. El navegador habla con el frontend y este con el backend.
- El subdominio está en Route 53: registro A hacia una IP elástica de la EC2. El nombre del dominio se pasa a Caddy por variable de entorno (`PUBLIC_DOMAIN`). El security group abre 80 y 443.

## Nomenclatura

Todo identificador de código, tabla, columna, módulo, ruta y clave JSON va en inglés. En español solo van los textos que ve la persona y los valores de los datos (por ejemplo `"cumple"`, `"pendiente"`, nombres de partidas y recintos).

| Español (documento original) | Código |
|---|---|
| Proyecto, Zona, Partida, Evidencia, Foto | `Project`, `Zone`, `WorkItem`, `Evidence`, `Photo` |
| fechaPlan, peso, criterios, fecha de corte, fecha de trabajo | `plannedDate`, `weightBp` (puntos base, 10.000 = 100 %), `criteria`, `cutoffDate`, `today` |
| estado del proyecto | `status`: `borrador`, `activo`, `archivado` |
| geocerca, plano | `geofence` (`radiusM`), `floorPlan` (`left`, `top`, `width`, `height`) |
| resultado, estado, banderas, criteriosOk, comentario | `result`, `status`, `flags`, `criteriaMet`, `comment` |
| capturadaEn, registradaEn, revisadaPor, revisadaEn, motivoRechazo | `capturedAt`, `registeredAt`, `reviewedBy`, `reviewedAt`, `rejectionReason` |
| fotos, fotoHash | `photos`, `hash` y `perceptualHash` |
| Panel (`/api/panel`) | `GET /dashboard` (`actualProgress`, `plannedProgress`, `deviationPoints`, `deviationDays`, `curve`, `lateWorkItems`, `statuses`) |
| Proyectos | `GET /projects`, `POST /projects`, `GET /projects/{projectId}`, `PATCH /projects/{projectId}` |
| `/proyecto`, `/evidencias` | `GET /projects/{projectId}`, `GET /projects/{projectId}/evidences?status=&workItemId=` (alias obsoletos: `GET /projects/current`, `GET /evidences`) |
| `PATCH /evidencias/:id` | `PATCH /projects/{projectId}/evidences/{id}` (probee-revision; alias obsoleto `PATCH /evidences/{id}`) |
| rol `auditor`, `revisor`, `mandante` | `Role.AUDITOR`, `Role.REVIEWER`, `Role.CLIENT`; headers `X-Role` y `X-Name` |
| error `{ error, campo }` | `{ error, field }` con mensaje en español |

Los valores de enums se conservan en español como datos: `cumple`, `observado`, `no_ejecutado`, `pendiente`, `verificada`, `rechazada`, `cumplida`, `observada`, `en_revision`, `atrasada`, y las banderas `foto_repetida`, `fuera_de_zona`, `foto_antigua`, `sin_ubicacion`.

## Modelo de datos

Entidades: `Proyecto`, `Zona`, `Partida`, `Evidencia` y `FotoEvidencia`.

Cambio frente al documento original: una evidencia tiene un arreglo de fotos (decisión 3 a).

```
FotoEvidencia { url, hash (SHA-256 hex), hashPerceptual, lat|null, lon|null, capturadaEn (ISO 8601) }
Evidencia {
  id, partidaId, auditor, fotos[1..3],
  resultado: cumple | observado | no_ejecutado,
  criteriosOk[], comentario (máx. 200),
  banderas[]: foto_repetida | fuera_de_zona | foto_antigua | sin_ubicacion  (por foto, unidas en la evidencia)
  estado: pendiente | verificada | rechazada,
  registradaEn, revisadaPor?, revisadaEn?, motivoRechazo?
}
```

Proyecto: `id`, `nombre`, `estado` (borrador, activo o archivado), `fechaCorte` (opcional; la semilla usa 2026-12-18), geocerca (`lat`, `lon`, `radioM` por defecto 150), `creadoEn`, `creadoPor`. Una organización tiene varios proyectos; recintos, partidas, evidencias y fotos llevan `project_id` en su llave. Zona: `id`, `nombre`, rectángulo en el SVG. Partida: `id`, `zonaId`, `nombre`, `pesoBp` en puntos base (suman 10.000), `fechaPlan`, `criterios[2..3]`.

El estado de una partida no se guarda: se calcula (RN-2).

## Reglas de negocio

- **RN-1.** Evidencia vigente: la última `verificada` por fecha de captura.
- **RN-2.** Estado de partida, en orden: `cumplida` (vigente con Cumple), `atrasada` (fecha del plan anterior a hoy, aunque tenga evidencia pendiente u observada), `observada` (vigente con Observado), `en_revision` (existe una `pendiente`), `pendiente` (fecha del plan hoy o posterior). Una vigente `no_ejecutado` no es cumplida ni observada: la partida cae a atrasada o pendiente según la fecha. Etiquetas secundarias (`statusNotes`): `en_revision` si existe una `pendiente` y `observada` si la vigente es Observado; se omiten en las cumplidas y cuando repiten el estado.
- **RN-3.** Avance real: suma de pesos de partidas `cumplida`. Avance del plan a una fecha: suma de pesos de partidas con fecha del plan igual o anterior.
- **RN-4.** Desviación en puntos = real menos plan (negativo es atraso).
- **RN-5.** Desviación en días: para cada partida con fecha del plan igual o anterior a hoy, desvío = fecha de verificación menos fecha del plan si está `cumplida`, u hoy menos fecha del plan si no. D = Σ(pᵢ·dᵢ) / Σpᵢ. Con la semilla, D = 70 / 59 = 1,2 días.
- **RN-6.** Banderas al guardar: `foto_repetida` (misma huella en otra evidencia capturada antes o a la misma hora; se marca la posterior; además se compara la huella perceptual), `fuera_de_zona` (distancia al centro mayor que el radio), `foto_antigua` (más de 24 h entre `capturadaEn` y `registradaEn`), `sin_ubicacion` (lat o lon nula).
- **RN-7.** Distancia por Haversine con R = 6.371.000 m.
- **RN-8.** Una bandera no bloquea el guardado: la evidencia queda `pendiente` y se destaca en Revisión.
- **RN-9.** Una evidencia `rechazada` no es vigente.

Decisiones sobre fechas y reloj:
- `foto_antigua` compara solo relojes reales: `capturadaEn` contra la hora real del servidor al guardar (`registradaEn`).
- La fecha de trabajo de un proyecto es su fecha de corte; si no tiene, es hoy en America/Santiago (`resolve_project_today`). Se usa en el panel, la revisión, el informe y el asistente. Con la fecha de corte de la semilla, T5 y el panel se comportan igual cualquier día.
- Las funciones de reglas reciben el "ahora" como parámetro y no leen el reloj.

Semáforo por recinto (RF-1, completado): rojo si alguna partida está atrasada; si no, amarillo si alguna está observada o en revisión; si no, verde si hay al menos una cumplida; en los demás casos, gris.

Panel: la lista de atrasadas (RF-10) muestra solo partidas con estado `atrasada`, ordenadas por días de atraso. La desviación en días sí considera a todas las partidas vencidas (RN-5). La curva grafica el plan por `fechaPlan` y el real por fecha de verificación de cada partida cumplida.

## Datos semilla y errores sembrados

Los de la sección 5 del documento original, sin cambios. Con hoy 2026-12-18: plan 59%, real 27%, desviación de 32 puntos. Hallazgos sembrados: foto repetida (E6), fuera de zona (E5), foto antigua (E7), observada por calidad (E4) y atrasadas sin evidencia (P04, P06, P11). Las evidencias E1 a E3 llevan fecha de verificación 10, 12 y 14 de diciembre.

## Criterios de aceptación

### Backend
- [x] T1: panel con la semilla da plan 59%, real 27%, desviación de −32 puntos y 1,2 días.
- [x] T2: estados de la semilla. Cumplidas P01, P05, P13. En revisión P07, P08, P09. Atrasadas P03 (con etiqueta en revisión), P04, P06, P11. Pendientes P02, P10, P12, P14, P15.
- [x] T3: banderas de la semilla. E5 `fuera_de_zona`, E6 `foto_repetida`, E7 `foto_antigua`; E1 a E4 sin banderas.
- [x] T9: Haversine entre dos puntos a 100 m difiere en 1 m o menos.
- [ ] T5 (servidor): confirmar una evidencia Cumple de P04 sube el real de 27% a 34% y P04 deja de estar atrasada.
- [ ] T6: rechazar sin motivo responde `400` con mensaje en español y no cambia nada.
- [ ] T7: la misma foto en otra partida produce `foto_repetida`.
- [ ] T8: ubicación nula se guarda con `sin_ubicacion` y el flujo continúa.
- [ ] El servidor recalcula el hash y las banderas, sin confiar en el cliente.
- [ ] Un rol sin permiso recibe 403 (Mandante no puede crear, confirmar ni rechazar; solo el Revisor confirma o rechaza).
- [x] `POST /seed/reset` responde 404 salvo con `ENABLE_DEMO_RESET=true`; con el flag activo exige `plan:approve` (403 sin él) y queda en el registro de actividad.
- [x] Variables de entorno sin secretos en el código.

### Frontend
- [ ] RF-1 y RF-2: plano SVG con semáforo y chip de estado con palabra; el color cambia al guardar o confirmar.
- [ ] RF-3 a RF-7: Auditar completo; registro en 60 s o menos y 5 toques o menos tras elegir la partida.
- [ ] RF-8 a RF-11: panel con 59% plan, 27% real, 32 puntos, gráfico y filtro por recinto.
- [ ] RF-12 a RF-14: revisión con foto, distancia y banderas; segunda confirmación si hay banderas; rechazo exige motivo.
- [ ] RF-15 y T10: informe imprimible que cabe en dos páginas A4.
- [ ] Todo funciona desde 360 px, texto de 16 px o más, botones de 48 px o más, estado vacío, de carga y de error en cada pantalla.
- [ ] Navegación inferior en celular y barra lateral en escritorio.
- [ ] Funciona en Safari de iOS y Chrome de Android recientes.

### Infraestructura
- [ ] Cada repo levanta en la EC2 con `./scripts/docker-up.sh up -d --build` y el sitio responde por HTTPS en el subdominio.
- [ ] En producción no corre LocalStack y las fotos se guardan en S3 real.
- [ ] La cámara y la ubicación funcionan en un celular real sobre ese HTTPS.
- [ ] Solo Caddy expone puertos al exterior.

## MVP

Desarrollos `probee-base`, `probee-auditar` y `probee-revision`, desplegados en la EC2 con Caddy. Es lo que permite registrar, revisar y ver el panel.

## Desarrollo completo

Se suma `probee-informe` (informe imprimible) y, si sobra tiempo y en este orden, los extras: verificación por visión por computador que solo sugiere, carga de plano propio y rol de auditor externo.

## Desarrollos

1. `probee-base`: modelo, migraciones, semilla, reglas (T1, T2, T3, T9), endpoints de lectura, roles por header, `DataSource` y pantallas Plano y Panel.
2. `probee-auditar`: captura de fotos, huellas, ubicación y `POST /evidencias`.
3. `probee-revision`: revisión, confirmar y rechazar.
4. `probee-informe`: informe imprimible.
5. Despliegue en EC2 con Caddy (su rama o dentro de `probee-base`, por decidir).

## Decisiones
- 2026-12-18 — El nombre final es probee; "Visado" no se usa.
- 2026-12-18 — Backend FastAPI con Postgres y S3 (LocalStack local) en lugar de Supabase; Next solo frontend con proxy. Reglas en Python con pytest.
- 2026-12-18 — Una evidencia lleva de 1 a 3 fotos (arreglo `fotos`), con ubicación, hora y huella por foto.
- 2026-12-18 — `foto_antigua` usa relojes reales; la fecha de verificación y los cálculos de plan usan `hoySimulado`; las reglas reciben el "ahora" por parámetro.
- 2026-12-18 — Semáforo completado: rojo, amarillo, verde si hay al menos una cumplida, gris en el resto.
- 2026-12-18 — La lista de atrasadas muestra solo estado `atrasada`; P03 (en revisión) cuenta en la desviación en días.
- 2026-12-18 — Una vigente `no_ejecutado` no es cumplida ni observada.
- 2026-12-18 — Roles por header con 403 en el backend; se ajusta al login más adelante.
- 2026-12-18 — `POST /seed/reset` solo con `ENABLE_DEMO_RESET=true`.
- 2026-12-18 — Se suma huella perceptual (dHash, Pillow, en el servidor) a la huella SHA-256 para `foto_repetida`; el hash se calcula sobre el archivo ya reducido.
- 2026-12-18 — Captura con `input capture="environment"` en vez de `getUserMedia`.
- 2026-12-18 — Todo se instala en una EC2, cada repo con su propio compose. Caddy (perfil `prod`) hace de proxy HTTPS y solo él publica puertos; LocalStack (perfil `local`) no se levanta en producción, donde se usa S3 real con rol de IAM. Dominio en Route 53.

- 2026-12-18 — Nomenclatura: código, base de datos y API en inglés; textos de interfaz y valores de datos en español (ver sección Nomenclatura). Espaciado semántico en todo el código.
- 2026-12-18 — El plano usa `left`, `top`, `width`, `height` y viewBox 100×88, con nombres de recinto de 4,6 unidades (16 px en 360 px de ancho).
- 2026-12-18 — En `probee-base` el navegador habla con route handlers de Next (`/api/*`) que reenvían al backend; no hay CORS en el navegador. `NEXT_PUBLIC_DATA_SOURCE` elige `http` o `memory`.
- 2026-12-18 — El botón Auditar de RF-2 se agrega en `probee-auditar`, cuando exista la pantalla.
- 2026-12-18 — Para RN-5 la fecha de verificación es `reviewedAt` (fecha UTC). Al confirmar (probee-revision) `reviewedAt` se guardará con la fecha de `simulatedToday` y la hora real. (Desde el 19 dic, la fecha de trabajo del proyecto.)

- 2026-12-18 — Rediseño visual: sistema de tokens y componentes de `pia-jira-frontend` (Inter, tokens semánticos, navy y azul de marca), espacio de trabajo claro para uso en terreno y sidebar oscura colapsable. Librerías: `lucide-react`, `recharts`, `class-variance-authority`, `react-zoom-pan-pinch`, `@fontsource-variable/inter`.
- 2026-12-18 — El plano es una planta arquitectónica dibujada en SVG (muros, butacas en arco, escenario, puertas, cotas, rótulo), con pines por partida y zoom táctil. El plano usa viewBox 1000×712 y los recintos de la semilla se ajustaron a esas coordenadas.
- 2026-12-18 — El menú muestra Plano y Panel a todos los roles; Auditar, Revisión e Informe aparecen como "Pronto" hasta sus desarrollos.
- 2026-12-18 — Las fotos de evidencia de la semilla son SVG de relleno en `public/seed-photos`, a reemplazar por fotos reales.

- 2026-12-18 — Sidebar y topbar copiadas de `pia-jira-frontend` y adaptadas: marca y colapso a riel, bloques con divisores, Buscar (⌘K) y Notificaciones, Menú, Otros (Ayuda con la lectura de estados), usuario con "Cambiar rol"; topbar con breadcrumb (proyecto / sección), indicadores (datos en vivo o de ejemplo, evidencias por revisar, fecha simulada), hoja de notificaciones móvil y barra de progreso de navegación. Se omitió el selector de tema (el espacio de trabajo es claro) y el menú de administración.
- 2026-12-18 — Las notificaciones muestran las evidencias pendientes con banderas u observadas. La búsqueda ⌘K lista páginas disponibles y partidas; elegir una partida abre `/plan?workItem=<id>` con el recinto y la partida seleccionados.

- 2026-12-18 — La pantalla Plano tiene una sidebar secundaria (hueco `SecondarySidebarSlot` del shell, alimentado por un portal) pegada a la principal, de borde a borde en alto. Muestra el árbol Proyecto > Planta general > recintos con cantidad de partidas, buscador y "Nuevo plano" (deshabilitado). El plano creado hoy es uno solo, derivado del proyecto.
- 2026-12-18 — Barra de controles de Plano copiada de los tickets de `pia-jira`: búsqueda, selector de recinto, filtro por estado, orden y alternador de vistas Plano (ícono de dashboard) y Kanban (ícono de capas). Buscar, recinto, filtro y orden se aplican a ambas vistas; en el plano atenúan los pines que no coinciden.
- 2026-12-18 — Kanban por estado de partida (Pendiente, Atrasada, En revisión, Observada, Cumplida). Tocar una tarjeta abre la partida en la vista Plano.

- 2026-12-18 — Se eliminó la sección de detalle del recinto bajo el plano. Elegir un pin del plano o una tarjeta del kanban abre la misma modal de detalle de la partida (estado, fecha del plan, peso, recinto, criterios, y cada evidencia con fotos, distancia al centro de la obra, banderas y datos de revisión). Tocar un recinto del plano solo lo marca y filtra; tocar de nuevo lo desmarca.

- 2026-12-18 — La tarjeta "Planta general" alterna entre vista Plana y vista 3D con un selector en su encabezado. La 3D usa Three.js (`three`, `@react-three/fiber`, `@react-three/drei`) con muros extruidos, escenario, butacas instanciadas, acceso, cabina y salidas; recintos teñidos por estado; órbita con mouse o táctil. Las etiquetas y los pines son HTML propio proyectado cada frame (no `Html` de drei, que provocaba errores de React al desmontar). El modelo se carga bajo demanda.

- 2026-12-19 — Multitenencia en una base compartida con `tenant_id` en cada tabla y llaves compuestas `(tenant_id, id)`. Cada organización se identifica por un slug, que se escribe en el login. Los datos anteriores pasan a la organización `demo` (migración 002).
- 2026-12-19 — Login real con JWT (correo y contraseña, bcrypt). Los administradores de plataforma son otra entidad, con su propio login y audiencia de token. Reemplaza los roles por header.
- 2026-12-19 — RBAC por módulo (plano, auditar, revisión, panel, informe, usuarios, asistente, MCP) con acciones ver, registrar y aprobar. Cada organización habilita sus módulos; un usuario solo otorga permisos que tiene. Los roles del MVP quedan como usuarios de ejemplo.
- 2026-12-19 — Backoffice de plataforma como app separada (`probee_backoffice`), publicada solo en `127.0.0.1`.
- 2026-12-19 — Escrituras: `POST /evidences` (multipart, 1 a 3 fotos; huellas y banderas en el servidor), `PATCH /evidences/{id}` (rechazar exige motivo), documentos y planos (`/documents`: JPG, PNG, WEBP, GIF, PDF, DWG y DXF, reconocidos por su contenido). Archivos en disco o S3, descargados con enlaces firmados y temporales.
- 2026-12-19 — Asistente por organización con Amazon Bedrock (Converse, `us.anthropic.claude-sonnet-4-6` configurable) y el rol de IAM. Usa las mismas herramientas y permisos que la web, pide confirmación antes de cambiar datos y nunca calcula resultados por su cuenta. Las instrucciones extra de cada organización se configuran en el backoffice.
- 2026-12-19 — Servidor MCP por organización en `/mcp/<slug>` (Streamable HTTP, respuestas JSON) con OAuth 2.1 por usuario: registro dinámico, PKCE S256, tokens ligados a la URL de la organización y tokens de renovación rotativos con detección de reúso.
- 2026-12-19 — Registro de actividad por usuario para la web, el asistente y MCP, incluidos ingresos e intentos sin permiso.
- 2026-12-19 — El atraso gana a en revisión y observada: P03 pasa a atrasada y entra en la lista de atrasadas. En revisión y observada quedan como etiquetas secundarias (`statusNotes`).
- 2026-12-19 — Varios proyectos por organización (migración 007, después de la 006 de ubicación de videos y audios). `projects` gana `status`, `created_at` y `created_by`; `simulated_today` pasa a `cutoff_date` opcional. Recintos, partidas, evidencias, fotos y videos o audios de evidencia usan llaves `(tenant_id, project_id, id)` con llaves foráneas compuestas; los archivos guardados llevan `project_id` opcional. El correlativo de evidencias es por proyecto y la foto repetida se busca dentro del proyecto.
- 2026-12-19 — Los pesos se guardan en puntos base enteros (`weight_bp`, suman 10.000) y las reglas suman enteros; el avance sale en porcentaje con decimales. La web muestra el peso con dos decimales.
- 2026-12-19 — Rutas por proyecto: `/projects/{projectId}` y sus `evidences`, `dashboard` y `report`. Las rutas anteriores (`/projects/current`, `/evidences`, `/dashboard`, `/report`) quedan como alias del primer proyecto activo por fecha de creación y se marcan obsoletas en OpenAPI. Un `projectId` ajeno o inexistente responde 404. Crear un proyecto exige `plan:write` y lo deja en borrador; activarlo exige además `plan:approve`.
- 2026-12-19 — El reinicio, la semilla y "cargar datos de ejemplo" del backoffice reemplazan solo el proyecto auditorio; los demás proyectos no se tocan. El asistente y MCP tienen `list_projects` y sus herramientas aceptan `projectId` opcional (por defecto el primer activo, y lo dicen).
- 2026-12-19 — La web elige el proyecto desde la barra superior y lo guarda en la sesión; sin proyectos muestra un estado vacío. El modo demo (memoria) sigue con un solo proyecto.
- 2026-12-19 — Quien tiene `plan:write` crea proyectos desde la web: "+ Nuevo proyecto" al final del selector de la barra superior, en la pantalla Proyectos, en el panel de proyectos del plano y en el estado vacío. El diálogo pide nombre y, opcionales, dirección y fechas de inicio y término; el proyecto nace en borrador y queda elegido. El selector muestra el estado de cada proyecto (Borrador, Activo, Archivado) y el árbol del plano lo dice bajo el nombre ("Proyecto · Activo"); el elegido muestra su planta y recintos, y tocar otro lo elige.
- 2026-12-19 — Pantalla Proyectos (menú, bajo Plano): una tarjeta por proyecto con estado, avance real y planificado, partidas y fecha de corte, o el aviso de que aún no tiene planos ni partidas. "Abrir" lo elige y va al plano; "Editar" (nombre, dirección, fechas y fecha de corte) exige `plan:write`; "Activar" y "Archivar" exigen `plan:approve`. Cualquier cambio de estado por `PATCH /projects/{id}` exige `plan:approve` (antes solo activar). `GET /projects` trae para cada proyecto su fecha de trabajo, avance real y planificado (mismas reglas del panel) y cantidad de partidas. La migración 008 agrega `address`, `start_date` y `end_date` (opcionales; el término no puede ser anterior al inicio).
- 2026-12-19 — Un proyecto archivado queda fijo: registrar evidencias (web, asistente o MCP) o adjuntarles videos o audios responde 409 con un mensaje claro. Se puede volver a activar.
- 2026-12-19 — Importación de un proyecto en borrador desde su ficha, presupuesto y Carta Gantt (bloque 2). La migración 009 agrega los datos del contrato al proyecto (moneda, valor UF, retención, IVA, gastos generales, utilidades, mandante, constructora y modalidad), las tablas `budget_chapters`, `budget_items` y `project_documents`, y a las partidas `edt_code`, `chapter`, `level` (piso), `planned_start`, `declared_pct`, `kind` (`pago` o `control`) y `source`; `zone_id` pasa a opcional. `stored_files.content_type` crece a 100 caracteres por el tipo de Excel.
- 2026-12-19 — El presupuesto y la Gantt en Excel se leen con código (openpyxl, valores calculados), sin modelo. El presupuesto se ubica por sus encabezados (Ítem, Descripción, Unidad, Cantidad, P.U., Total); cantidad por precio que no da el total y capítulos que no suman el costo directo son advertencias, no errores. La Gantt se lee de la hoja Programa: piso desde el nombre ("piso 5", "nivel -2", "subterráneo"), capítulo desde el primer nivel de la EDT y fecha de corte desde la cabecera.
- 2026-12-19 — Peso de cada partida: el costo directo de su capítulo repartido entre sus actividades según su duración, en puntos base con mayor resto (suman exactamente 10.000). Los hitos y las actividades cuyo capítulo no está en el presupuesto son de control, con peso 0. Una actividad por piso es una partida para todo el piso; sin piso es del proyecto completo. Sin presupuesto, los pesos salen solo de la duración, con advertencia.
- 2026-12-19 — La ficha en PDF la lee el asistente de la organización y responde JSON validado. Si el asistente está apagado o falla, el paso se salta con una advertencia y los datos se completan a mano. Lo leído se guarda en el resumen del archivo para no volver a pedirlo.
- 2026-12-19 — Flujo con `plan:write`: `POST /projects/{id}/imports` (sube y reconoce cada archivo), `GET /projects/{id}/imports/proposal` (propuesta con el origen de cada dato y advertencias; usa el último archivo de cada tipo) y `POST /projects/{id}/imports/apply` (reemplaza partidas y presupuesto del borrador; rechaza pesos que no suman 100 % y proyectos con evidencias). Activar sigue exigiendo `plan:approve`. `GET /projects/{id}/documents` y `GET /documents?projectId=` filtran los documentos por proyecto.
- 2026-12-19 — Web: "Cargar documentos" en la tarjeta de un proyecto en borrador abre un asistente en cuatro pasos (documentos, proyecto y contrato, partidas, advertencias) y al final ofrece activarlo. Los montos solo se ven en el paso del presupuesto; las partidas muestran pesos en porcentaje (el módulo `budget` llega después). En el plano, un proyecto sin recintos muestra sus partidas en tabla, filtrable por piso y capítulo.
- 2026-12-19 — Con los archivos del Edificio Mirador Los Aromos: 113 partidas (108 de pago y 5 de control), pesos 100 %, corte 15-12-2027 y avance planificado 28,36 % a esa fecha (la curva S del documento, que prorratea por días, marca entre 24,8 % y 34,5 % de fin de noviembre a fin de diciembre).
- 2026-12-19 — Láminas del plano (bloque 3). La migración 010 agrega `plan_sheets` (nombre, código, pisos que cubre, imagen, archivo de origen y página, encuadre del DXF y recintos propuestos), `sheet_layers` (capas de especialidad: eléctrica, sanitaria, estructura u otra) y `zones.sheet_id`. Los recintos sin lámina siguen siendo el dibujo propio del auditorio.
- 2026-12-19 — Una lámina se sube como DXF (preferido), PDF (se elige la página) o imagen, y el servidor la convierte en PNG de 2.400 px por el lado largo: PDF con pypdfium2 (pymupdf queda fuera por ser AGPL), DXF con ezdxf y Pillow (DejaVu en la imagen de Docker para tildes y eñes). El archivo original queda en los documentos del proyecto como plano o especialidad.
- 2026-12-19 — Recintos propuestos sin modelo desde el DXF: cada texto de recinto ("DEPTO X01 · 3D2B · 76,0 m²", "PASILLO", "E01", "B01") toma su celda de la grilla de ejes y se extiende a las vecinas mientras ningún muro cierre ese lado; sin grilla, la polilínea cerrada más chica que lo contiene. Las notas largas y el marco de la lámina no cuentan. Con los DXF del Mirador: 10 recintos en ARQ-01 y 48 en ARQ-02 (34 estacionamientos, 13 bodegas y el núcleo). La persona los revisa antes de guardarlos.
- 2026-12-19 — Una capa DXF se dibuja con el encuadre de su lámina y en el color de su especialidad, sin las capas de arquitectura (`A-…`) ni el rótulo, para que calce encima; en la web se superpone con "multiplicar". Una capa PDF o imagen debe tener el mismo encuadre que la planta.
- 2026-12-19 — Rutas con `plan:read` para leer y `plan:write` para cambiar (un proyecto archivado responde 409): `GET/POST /projects/{id}/sheets`, `PATCH/DELETE /projects/{id}/sheets/{sheetId}`, `POST /projects/{id}/sheets/{sheetId}/layers`, `DELETE …/layers/{layerId}`, `PUT /projects/{id}/sheets/{sheetId}/zones` (reemplaza todos los recintos; quitar uno con partidas o borrar una lámina con ellas responde 409) y `PATCH /projects/{id}/work-items/{workItemId}/zone`.
- 2026-12-19 — Web: con láminas, Plano muestra pestañas por lámina, selector de piso, capas que se prenden y apagan, zoom y la lista de partidas del piso. Entran las partidas de todo el piso (como las trae la Gantt) y las de los recintos de la lámina; un recinto se pinta según las partidas que tiene en ese piso, y uno sin piso se ve en todos. "Editar recintos" permite arrastrar rectángulos, nombrarlos, usar los propuestos y guardarlos juntos. "Agregar lámina" (también en el estado vacío y sobre la tabla de partidas) pide archivo, nombre, código y pisos ("2-14", "-2, -1") con una guía en pantalla. En el detalle de una partida, quien tiene `plan:write` elige su recinto.
- 2026-12-19 — Estado de pago, declarado contra verificado (bloque 4). La migración 011 agrega `payment_statements` (número correlativo por proyecto, fecha de corte, estado, cifras del contrato usadas, totales en UF como NUMERIC y en pesos enteros, valor UF, quién preparó, envió y revisó, comentario de revisión) y `payment_statement_lines` (contratado, declarado, verificado, acumulado, anterior, período y evidencias aprobadas), `projects.payment_mode` (`hito` por defecto o `parcial`) y `evidences.progress_pct` (0 a 100, opcional). Nuevo módulo `budget` («Presupuesto y pagos»): ver precios, montos y estados (read), cargar presupuesto y preparar estados (write) y aprobar u observar (approve). Se habilita en todas las organizaciones; en la demo lo tienen administración (read, write, approve) y mandante (read, approve); auditor y revisor no. Los permisos por proyecto y empresas quedan para el bloque 7.
- 2026-12-19 — Cálculo (helpers puros en `shared/helpers/payment`, con Decimal): contratado por partida = costo directo total × `weight_bp` / 10.000 (al centavo, las centésimas sobrantes van a los mayores restos para que sumen el total). Sin presupuesto, 400. No se pagan partidas de control ni de peso 0. Se paga lo verificado, no lo declarado: solo cuentan evidencias aprobadas por el revisor hasta la fecha de corte y vale la última; en modo hito la partida vale 100 % si esa evidencia cumple, si no 0 %; en modo parcial vale su `progress_pct` (si no trae y cumple, 100 %; si no cumple, 0 %). Lo declarado (de la Gantt, editable en el borrador) que falta verificar es «por verificar». Anterior = suma de los períodos de los estados aprobados antes; período = acumulado − anterior. Gastos generales y utilidades sobre el costo directo del período; neto = período + GG + utilidades; retención e IVA sobre el neto; total = neto + IVA − retención. Montos en UF a 2 decimales; en pesos, enteros con el valor UF del contrato.
- 2026-12-19 — Ciclo y rutas por número (`/projects/{id}/payment-statements/{n}`): preparar (POST), recalcular, cambiar el declarado de una línea (PATCH `/lines/{workItemId}`) y enviar con `budget:write`; aprobar y observar (con comentario) con `budget:approve`. Un aprobado ya no cambia. Solo uno sin aprobar a la vez; la fecha de corte (por defecto la fecha de trabajo) va después del último aprobado; el proyecto debe estar activo y uno archivado da 409. Un observado se puede recalcular, corregir y enviar de nuevo. No hay eliminar. El modo de pago lo cambia quien tiene `budget:write` y se fija con el primer estado de pago. En modo parcial el % se anota al registrar y al revisar (web, asistente y MCP). Todo queda en la actividad.
- 2026-12-19 — Montos según permiso: sin `budget:read` no se ven el valor UF del contrato (GET de proyecto, crear, editar, aplicar importación, asistente y MCP), ni los montos de la propuesta de importación (costo directo, capítulos, monto del contrato, valor UF y montos en avisos); solo porcentajes. Al aplicar la importación sin ese permiso el valor UF se toma del presupuesto. Asistente y MCP: `list_payment_statements` y `get_payment_statement` (`budget:read`); `prepare_payment_statement`, `recalculate_payment_statement`, `update_declared_progress` y `submit_payment_statement` (`budget:write`); `approve_payment_statement` y `observe_payment_statement` (`budget:approve`). Las de escritura solo se ofrecen donde se permite escribir, quedan en la actividad y enviar, aprobar u observar se hace solo si la persona lo pide.
- 2026-12-19 — Web: «Estados de pago» (con `budget:read`) lista número, corte, estado y total en UF y pesos; «Preparar estado de pago» con `budget:write`. El detalle filtra por piso y capítulo, muestra contratado, declarado (editable en el borrador), verificado, por verificar, acumulado, anterior y período con enlace a las evidencias aprobadas, y el resumen con GG, utilidades, neto, IVA, retención y total en UF y en pesos. Se imprime en A4 con mandante, constructora, contrato y firmas. Proyectos > Editar elige el modo de pago; Auditar y Revisar piden «Avance de la partida (%)» en modo parcial.
- 2026-12-19 — Criterios desde especialidades (migración 014, `criteria_proposals` y `work_items.criteria_sources`): las capas eléctrica, sanitaria y de estructura, los planos de referencia (unilineal, corte) y la memoria de la ficha proponen criterios de revisión para partidas que ya existen. No crean partidas ni cambian pesos. Cada propuesta guarda partida, piso, texto, disciplina, origen («ELE-01 · EL-TABL», «ARQ-03», «Ficha · memoria eléctrica»), método (`reglas` o `modelo`) y estado (`propuesto`, `aceptado`, `descartado`).
- 2026-12-19 — Reglas (helpers puros en `shared/helpers/criteria`, sin modelo): se resume el DXF por capa (símbolos y textos) y se reconocen las capas por nombre (EL-TABL, EL-ALUMB, EL-ENCH, EL-CIRC, S-AP-FRIA, S-AP-CAL, S-ALC, S-ARTEF, E-MURO, E-LOSA). Textos cortos con cantidades y códigos («8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01»). Se asignan a las partidas de pago de cada piso de la lámina por disciplina y nombre (eléctrica y sanitaria → «Instalaciones embutidas»; artefactos → «artefactos»; muros y losas → «Obra gruesa»; NPT del corte → «Pisos» de ese piso). Un DXF que no es lámina ni capa se lee como referencia (circuitos del unilineal, niveles del corte). Capas en PDF o imagen: aviso, solo el modelo.
- 2026-12-19 — Modelo (si la organización tiene asistente): recibe el resumen de capas, las partidas de los pisos y el texto de la ficha; responde JSON validado con Pydantic. Se descartan partidas inexistentes o fuera de los pisos, criterios inválidos y repetidos. Sin asistente o si falla, solo reglas y un aviso.
- 2026-12-19 — Rutas `/projects/{id}/criteria-proposals`: POST propone (por lámina con `sheetId` o todo el proyecto), GET lista con filtros de piso, disciplina y estado (`plan:read`); `/accept` y `/discard` en lote y PATCH `/{id}` edita el texto de un propuesto (`plan:write`). Aceptar agrega el texto a `work_items.criteria` sin duplicar y guarda su origen; un descartado se puede aceptar después. No se vuelve a proponer lo que ya está en la partida o ya se propuso. Proyecto archivado: 409. Todo queda en la actividad. Asistente y MCP: `list_criteria_proposals` (lectura); proponer y aceptar se hace en la web.
- 2026-12-19 — Web: «Proponer criterios» en la lámina (con capas) y en «Criterios» (todo el proyecto), que dice cuántos se propusieron y con qué método. «Criterios» agrupa por piso y partida, filtra por piso, disciplina y estado, y acepta, edita o descarta uno a uno o en lote; sin `plan:write` solo se ve. El detalle de la partida y Revisar muestran el origen de cada criterio; Auditar los muestra como casillas, como antes.
- 2026-12-20 — Presupuesto y Gantt en PDF (bloque 6): el Excel sigue siendo el camino principal. Un PDF marcado (o nombrado) como presupuesto o Gantt lo transcribe el modelo por lotes de 3 páginas, hasta 30 páginas y 20 MB, con 2 intentos por lote. Con pypdfium2 se envía el texto de cada página; si una página no trae texto, se envía su imagen y se avisa. El modelo solo transcribe filas (código, descripción, unidad, cantidad, P.U., total; o ID, EDT, actividad, duración, inicio, fin, % plan y % real, predecesoras), la fecha de corte y los parámetros (UF, GG, utilidades, IVA). La respuesta es JSON validado con Pydantic fila por fila: lo inválido se omite con un aviso.
- 2026-12-20 — Lo transcrito pasa por el mismo armado que el Excel (`assemble_budget` y `assemble_gantt`): cantidad × P.U. contra el total, capítulos contra el costo directo, pisos, capítulos, hitos y pesos por capítulo y duración. Cada dato leído así lleva origen «archivo · página N · modelo» y la propuesta marca qué partidas, capítulos y campos del proyecto leyó el modelo (`readByModel`, `page`, `modelFields`). Lo que no cuadra o falta (páginas no leídas, filas repetidas, páginas en imagen) va como advertencia.
- 2026-12-20 — La transcripción se guarda en el resumen del archivo (`pdfTranscription`), como la ficha: reabrir la propuesta o aplicarla no vuelve a llamar al modelo (aplicar arma los capítulos e ítems del presupuesto desde ahí). El consumo en tokens queda en la actividad («Lectura de PDF con el modelo»). Sin asistente configurado, o si el modelo falla en todo, se avisa y se pide el Excel; no se inventa nada.
- 2026-12-20 — Web: «Cargar documentos» acepta PDF en presupuesto y Gantt con el aviso «Se leerá con el asistente; revisa los datos antes de aplicar». En la revisión, lo leído por el asistente lleva la marca «Asistente · pág. N» (con el origen al pasar el mouse) y un aviso arriba con la cantidad de advertencias.
- 2026-12-20 — Permisos por proyecto y empresas (bloque 7, migración 015): tabla `project_permissions` (organización, proyecto, persona, módulo, acción, quién y cuándo lo dio; única por las cinco primeras) y `tenant_users.company`. Lo efectivo en un proyecto es organización ∪ ese proyecto; nunca resta. En un proyecto solo se dan plano, auditar, revisión, panel, informe y presupuesto; usuarios, asistente y MCP son de la organización. Una persona puede no tener permisos de organización y trabajar solo en sus proyectos; `budget` se resuelve por proyecto.
- 2026-12-20 — Un proyecto donde la persona no tiene ningún permiso no existe para ella: 404 «No se encontró el proyecto» en la web (`/projects/{id}/...` y `?projectId=`), el asistente, MCP y el enlace de captura (no 403); con algún permiso en la obra pero no el de la acción, 403. `require_project_permission` toma el proyecto de la ruta `/projects/{project_id}/...` y entrega a la ruta el usuario con los permisos efectivos de ese proyecto; `GET /projects`, `list_projects` y el proyecto por defecto solo muestran los visibles. Las herramientas se ofrecen si se pueden usar en la organización o en algún proyecto y se revisan con los permisos del proyecto al ejecutarlas; MCP sigue pidiendo su alcance. El enlace de captura revisa los permisos del proyecto del enlace. Las rutas antiguas sin proyecto usan solo los de la organización.
- 2026-12-20 — Personas de un proyecto: `GET /projects/{id}/members` (`users:read`), `PUT /users/{id}/projects/{projectId}/permissions` (agrega o cambia; vacío quita) y `DELETE /projects/{id}/members/{userId}` (`users:write`, solo se da lo que uno tiene en ese proyecto); todo queda en la actividad. `PATCH /users/{id}` acepta `company`. La empresa de quien registra, revisa, prepara, envía y aprueba se guarda en la evidencia y el estado de pago como era en ese momento, y se muestra junto al nombre (también en el informe y la versión A4). Web: botón «Personas» en cada proyecto y menú según el proyecto elegido. La web no tiene pantalla de usuarios: la empresa y los proyectos de cada persona se ven en el backoffice.
- 2026-12-20 — Semilla demo: `constructora@demo.probee.cl` (Carla Constructora, Constructora demo; en el auditorio plano ver, auditar ver y registrar, panel ver, presupuesto ver y preparar) e `inspector@demo.probee.cl` (Iván Inspector, Inspección técnica demo; en el auditorio plano, auditar, panel e informe ver, revisión ver y aprobar; sin presupuesto), ambos sin permisos de organización y con la clave demo. El reinicio de la demo los deja otra vez así. Las cuentas demo existentes reciben su empresa si no tienen. El auditorio no tiene presupuesto cargado: para preparar un estado de pago ahí hay que importarlo.
- 2026-12-20 — `create_project` (PR #22) por el asistente y MCP exige `plan:write` de la organización, como el botón "Nuevo proyecto" de la web: un `plan:write` que alguien tenga solo en una obra no alcanza y la herramienta ni se le ofrece (`organization_only` en el registro). No recibe `projectId`, así que no se resuelve un proyecto por defecto. No da permisos de proyecto: quien lo crea lo ve porque sus permisos de organización valen en todas las obras.
- 2026-12-20 — Quien revisa puede confirmar una evidencia con otro resultado (`result` en `PATCH /evidences/{id}`, solo al confirmar; el MCP lo acepta en `review_evidence`). Si el resultado final es «cumple», los criterios de la partida quedan cumplidos. Lo que declaró el auditor se guarda en `evidences.declared_result` (migración 016) y se muestra en la revisión. Reabrir no restaura el resultado anterior. En la web, una evidencia observada o no ejecutada tiene el botón «Confirmar como «Cumple»» junto a «Confirmar».
- 2026-12-20 — Plano al cargar el proyecto. El asistente de carga tiene una cuarta casilla «Plano» (DXF, PDF o imagen, opcional). Al guardar las partidas, `POST /projects/{id}/imports/arrange-plan` (`plan:write`) arma la lámina con el último plano cargado, acepta los recintos que se leyeron y ubica cada partida de pago en su recinto: primero reglas (palabras del nombre contra el nombre del recinto) y, si la organización tiene asistente, el modelo solo para las dudosas, validando los ids contra los recintos reales. El modelo también redacta de 2 a 4 criterios de calidad para las partidas sin criterios, que se guardan de una vez con el origen «Sugerido por IA» (`criteria_sources`) y se corrigen desde el detalle de la partida. Los hitos no se ubican. Se puede repetir sin duplicar la lámina; si algo falla las partidas ya están guardadas y queda una advertencia. Nada de esto decide avance ni pago.
- 2026-12-20 — «Criterios de calidad con IA» en la pantalla de criterios: `POST /projects/{id}/quality-criteria` (`plan:write`) pide al modelo criterios para las partidas de pago sin criterios, sin necesitar planos. Los acepta de una vez con el origen «Sugerido por IA»; sin asistente en la organización devuelve una advertencia y no cambia nada. Es el mismo servicio que usa la carga del proyecto.
- 2026-12-20 — Especialidades al cargar el proyecto. El asistente de carga tiene una casilla «Especialidades» que admite varios archivos (tipo `especialidad`). Al guardar, `arrange-plan` agrega cada uno como capa de la lámina, con la disciplina deducida del nombre del archivo (eléctrica, sanitaria, estructura u otra; `infer_layer_discipline`) y sin repetir capas ya agregadas. Una especialidad que no calza con el encuadre del plano queda como advertencia y no frena el resto. Con capas, «Proponer criterios» ya puede leer los dibujos.

## Pendientes
- Nombre del subdominio y de la zona en Route 53 (valor de `PUBLIC_DOMAIN`).
- Nombre y región del bucket S3 de producción, y el rol de IAM de la instancia con permiso sobre ese bucket.
