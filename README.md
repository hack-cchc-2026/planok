<div align="center">

# Probee

**Verifica el avance de una obra con fotos geolocalizadas. Las reglas son código, la decisión es de una persona.**

[![Hack CChC 2026](https://img.shields.io/badge/Hack%20CChC-2026-0B2545)](#)
[![Track](https://img.shields.io/badge/track-Agentes%20para%20la%20cadena%20de%20valor-2563EB)](#)
[![Backend](https://img.shields.io/badge/backend-FastAPI%20%C2%B7%20PostgreSQL-009688)](probee_backend)
[![Frontend](https://img.shields.io/badge/frontend-Next.js%2015%20%C2%B7%20React%2019-000000)](probee_frontend)
[![Estado](https://img.shields.io/badge/estado-MVP%20en%20desarrollo-F59E0B)](#estado-y-hoja-de-ruta)

Equipo **PlanOK** · Hack 2026 CChC · 18 al 20 de diciembre de 2026

**[Ver demo en vivo](https://formula-acrobat-compounds-financial.trycloudflare.com/plan)**

[El problema](#el-problema) · [La solución](#la-solución) · [Cómo funciona](#cómo-funciona) · [Arquitectura](#arquitectura) · [Empezar](#empezar-en-local) · [Hoja de ruta](#estado-y-hoja-de-ruta)

</div>

---

## El problema

Medir el avance real de una obra depende hoy de informes manuales, fotos sueltas sin contexto y planillas que nadie puede contrastar. Eso deja tres huecos:

- **No hay evidencia confiable.** Una foto sin hora ni ubicación no prueba nada, y la misma foto puede reutilizarse en otra partida.
- **La desviación se descubre tarde.** Cuando el atraso aparece en el informe mensual, ya costó plazo y dinero.
- **La decisión se diluye.** Si un sistema opaco "aprueba" el avance, nadie responde por el resultado.

## La solución

Probee convierte cada foto tomada en terreno en una **evidencia verificable** y mide, partida por partida, cuánto se desvía la obra de su planificación.

| Principio | Qué significa en el producto |
|---|---|
| **Determinista** | Estados, avance, desviación y banderas son funciones puras y probadas. Ningún modelo decide un resultado. |
| **Evidencia a la vista** | Cada resultado muestra su foto, hora, ubicación y auditor. |
| **Una persona decide** | El sistema solo señala. Un revisor confirma o rechaza cada evidencia dudosa, y el rechazo exige un motivo. |
| **Simple para terreno** | Español claro, sin jerga ni siglas, una acción principal por pantalla, desde 360 px y con luz solar. |

**Caso de prueba:** un auditorio tratado como obra en construcción, con 5 recintos y 15 partidas, y errores sembrados a propósito para demostrar cada control.

## Cómo funciona

```mermaid
flowchart LR
    A[Auditor<br/>toma 1 a 3 fotos] --> B[Servidor<br/>recalcula huella y banderas]
    B --> C{¿Hay banderas?}
    C -- No --> D[Evidencia pendiente]
    C -- Sí --> D2[Evidencia pendiente<br/>destacada]
    D --> E[Revisor<br/>confirma o rechaza]
    D2 --> E
    E -- Confirma --> F[Partida cambia de estado]
    E -- Rechaza con motivo --> G[No cuenta como vigente]
    F --> H[Panel e informe<br/>para el mandante]
```

### Roles

Sin login en el MVP: la persona elige su rol y nombre al abrir, y el backend hace cumplir los permisos.

| Rol | Puede | Pantallas |
|---|---|---|
| **Auditor** | Registrar evidencias en terreno | Plano, Auditar, Panel |
| **Revisor** | Confirmar o rechazar evidencias | Revisión, Panel, Plano, Informe |
| **Mandante** | Consultar el avance (solo lectura) | Panel, Plano, Informe |

### Controles automáticos

El servidor calcula las banderas al guardar y no confía en lo que envía el cliente. Una bandera **no bloquea** el guardado: deja la evidencia pendiente y la destaca en Revisión.

| Bandera | Se activa cuando |
|---|---|
| `foto_repetida` | Otra evidencia tiene la misma huella SHA-256 o una huella perceptual (dHash) casi idéntica. Se marca la posterior. |
| `fuera_de_zona` | La distancia (Haversine) al centro de la obra supera el radio de la geocerca, 150 m por defecto. |
| `foto_antigua` | Pasaron más de 24 h entre la captura y el registro. |
| `sin_ubicacion` | La foto no trae latitud o longitud. |

### Estado de cada partida

Se **calcula siempre, nunca se guarda**, y se evalúa en este orden:

`cumplida` → `atrasada` → `observada` → `en_revision` → `pendiente`

Una partida vencida que no está cumplida queda `atrasada` aunque tenga evidencia pendiente u observada. Esa información va como etiqueta secundaria (`statusNotes`: `en_revision`, `observada`) y la interfaz la muestra como «Atrasada · en revisión».

- **Avance real** = suma de los pesos de las partidas cumplidas.
- **Avance planificado** = suma de los pesos de las partidas con fecha de plan igual o anterior a hoy.
- **Desviación** = real menos plan, en puntos y en días ponderados por peso.

Con los datos de ejemplo: plan **59 %**, real **27 %**, desviación de **−32 puntos** y **1,2 días**.

Las reglas completas (RN-1 a RN-9) están en [`docs/probee-mvp.md`](docs/probee-mvp.md).

## Probee como agente: las cinco preguntas

Las bases piden que toda solución responda cinco preguntas. Esta es la respuesta de Probee.

| Pregunta | Respuesta |
|---|---|
| **¿Quién es su dueño?** | El revisor de la obra (oficina técnica o jefatura de obra). Él responde por cada evidencia que confirma o rechaza. |
| **¿Cuándo actúa?** | Cada vez que un auditor registra una evidencia: calcula huellas, banderas, estado de la partida y desviación al instante. |
| **¿Hasta dónde llega sola?** | Calcula y señala. No confirma ni rechaza evidencias, y una evidencia sin confirmar no cuenta como avance. |
| **¿Cómo se corrige?** | El revisor rechaza con un motivo y la evidencia deja de ser vigente. Las reglas son código visible y probado, no un modelo opaco. |
| **¿Qué necesita para funcionar en una empresa real?** | Importar el plano y las partidas de la obra, acceso con login real, almacenamiento de fotos propio y un piloto con auditores en terreno. Hoy no existe nada de eso: el MVP usa un solo proyecto de ejemplo y roles sin login. |

## Arquitectura

```mermaid
flowchart TB
    subgraph Navegador
        UI[Next.js 15 · React 19<br/>Plano 2D/3D · Panel · Kanban]
        DS[Capa DataSource<br/>memory o http]
        UI --> DS
    end
    subgraph Servidor
        PX[Route handlers de Next<br/>proxy /api/*]
        API[FastAPI /api/v1<br/>router → service → repository → model]
        RULES[Reglas puras<br/>helpers + pytest]
        DB[(PostgreSQL<br/>pgvector)]
        S3[(S3<br/>LocalStack en local)]
        API --> RULES
        API --> DB
        API --> S3
    end
    DS --> PX --> API
```

- El navegador solo habla con Next. No hay CORS en el navegador porque los route handlers reenvían al backend.
- La interfaz **funciona sin backend** con datos de ejemplo (`NEXT_PUBLIC_DATA_SOURCE=memory`), lo que permite desarrollar y demostrar de forma independiente.
- Las reglas son helpers de Python puro que reciben el "ahora" como parámetro, por lo que son reproducibles en cualquier fecha.

### Stack

| Capa | Tecnología |
|---|---|
| Frontend | Next.js 15, React 19, TypeScript estricto, Tailwind CSS, Recharts, Three.js con React Three Fiber, `react-zoom-pan-pinch`, Vitest |
| Backend | FastAPI, Pydantic 2, SQLAlchemy 2 async, asyncpg, Alembic, pytest |
| Datos | PostgreSQL con pgvector, S3 para las fotos (LocalStack en local) |
| Infraestructura | Docker Compose por repositorio, EC2, Caddy con HTTPS automático, Route 53 |

### Estructura del repositorio

```
planok/
├── probee_backend/     API, modelo de datos, migraciones, semilla y reglas de negocio
│   ├── src/modules/    project · evidence · dashboard · seed · health
│   ├── src/shared/     enums, schemas y helpers de reglas
│   ├── alembic/        migraciones versionadas
│   └── seed/           datos de ejemplo (fuente de verdad)
├── probee_frontend/    interfaz web
│   └── src/modules/    plan · dashboard · session
├── docs/               especificación y decisiones (probee-mvp.md)
└── README.md
```

## Empezar en local

### Requisitos

- Docker y Docker Compose
- Node.js 20 o superior y pnpm (solo para correr pruebas o desarrollar sin Docker)
- Python 3.11 (solo para correr pruebas del backend sin Docker)

### 1. Backend

Crea la red `probee-network`, que luego usa el frontend.

```bash
cd probee_backend
cp .env.example .env
env -u DB_HOST ./scripts/docker-up.sh up -d --build
```

La API queda en `http://localhost:8010/api/v1/health`.

### 2. Frontend

Requiere el backend levantado.

```bash
cd probee_frontend
cp .env.example .env
./scripts/docker-up.sh up -d --build
```

La interfaz queda en `http://localhost:3010`.

### Solo la interfaz, sin backend

```bash
cd probee_frontend
cp .env.example .env
# en .env: NEXT_PUBLIC_DATA_SOURCE=memory
pnpm install
pnpm dev
```

### Variables de entorno

Cada carpeta trae su `.env.example` con comentarios. El backend falla al arrancar si falta alguna variable (*fail-fast*), y el archivo `.env` nunca se versiona.

| Variable | Dónde | Para qué |
|---|---|---|
| `API_PREFIX` | ambos | Prefijo de la API. Debe coincidir en los dos. |
| `ENABLE_DEMO_RESET` | backend | Habilita `POST /seed/reset`. Mantener en `false` en producción. |
| `CORS_ORIGINS` | backend | Orígenes permitidos. |
| `BACKEND_URL` | frontend | URL del backend vista desde el servidor de Next. No llega al navegador. |
| `NEXT_PUBLIC_DATA_SOURCE` | frontend | `http` (backend real) o `memory` (datos de ejemplo). |

## API

Prefijo `/api/v1`. Los roles viajan en los headers `X-Role` y `X-Name`.

| Método | Ruta | Estado | Descripción |
|---|---|---|---|
| `GET` | `/health` | Listo | Verificación de salud. |
| `GET` | `/projects/current` | Listo | Proyecto, recintos y partidas. |
| `GET` | `/evidences?status=&workItemId=` | Listo | Evidencias con filtros. |
| `GET` | `/dashboard` | Listo | Avance real y plan, desviación, curva y atrasadas. |
| `POST` | `/seed/reset` | Listo | Restablece la semilla. Responde 404 salvo con `ENABLE_DEMO_RESET=true`; con el flag activo exige el permiso `plan:approve` y queda en el registro de actividad. |
| `POST` | `/evidences` | Pendiente | Registra una evidencia (multipart, 1 a 3 fotos). |
| `PATCH` | `/evidences/{id}` | Pendiente | Confirma o rechaza (solo Revisor). |
| `GET` | `/report` | Listo | Datos del informe imprimible: avance, curva, recintos, atrasadas, hallazgos y evidencia de respaldo (Mandante y Revisor). |

Los errores responden `400` con `{ "error": "...", "field": "..." }` y un mensaje en español. Un rol sin permiso recibe `403`.

## Pruebas y calidad

```bash
# Backend
cd probee_backend
pip install -r requirements-dev.txt
pytest

# Frontend
cd probee_frontend
pnpm install
pnpm test          # Vitest
pnpm typecheck     # TypeScript estricto
pnpm lint          # ESLint
```

Escenarios cubiertos por las pruebas del backend sobre la semilla:

| Prueba | Verifica |
|---|---|
| T1 | Panel con plan 59 %, real 27 %, desviación de −32 puntos y 1,2 días. |
| T2 | Estado correcto de cada una de las 15 partidas. |
| T3 | Banderas esperadas en las evidencias sembradas. |
| T9 | Haversine con una diferencia de 1 m o menos a 100 m. |

## Estado y hoja de ruta

| Desarrollo | Alcance | Estado |
|---|---|---|
| `probee-base` | Modelo, migraciones, semilla, reglas, lectura, roles, Plano (2D, 3D y kanban) y Panel | Listo |
| `probee-auditar` | Captura de fotos, huellas, ubicación y `POST /evidences` | Listo |
| `probee-revision` | Revisión, confirmar y rechazar | Listo |
| `multitenancy-rbac` | Organizaciones con slug, login JWT, permisos por módulo y backoffice de plataforma | Listo |
| `tenant-assistant-mcp` | Asistente por organización (Bedrock, Anthropic, OpenAI, Gemini), MCP con OAuth 2.1, documentos y planos, registro de actividad | Listo |
| `probee-informe` | Informe imprimible en dos páginas A4 | Listo |
| Despliegue | Lightsail con Caddy y HTTPS; almacenamiento en disco (S3 real pendiente) | Listo |
| Extras | Visión por computador que solo sugiere, plano propio y auditor externo | Si sobra tiempo |

**Fuera del MVP:** varios proyectos por organización, modo sin conexión, notificaciones y lectura automática de planos.

## Demo en vivo

La versión desplegada está en [18-207-124-240.sslip.io](https://18-207-124-240.sslip.io). Se ingresa con la organización `demo` y un usuario de ejemplo (pide la contraseña al equipo).

## Organizaciones, permisos, asistente y MCP

- **Organizaciones (multitenencia):** cada una se identifica por un slug que se escribe al ingresar, con sus propios datos, módulos y usuarios en una base compartida (`tenant_id`).
- **Permisos por módulo (RBAC):** plano, auditar, revisión, panel, informe, usuarios, asistente y MCP, con las acciones ver, registrar y aprobar. Los antiguos roles quedan como usuarios de ejemplo de la organización `demo` (`admin@`, `auditor@`, `revisor@` y `mandante@demo.probee.cl`, contraseña `DEMO_USER_PASSWORD`).
- **Backoffice de plataforma** (`probee_backoffice/`): organizaciones, módulos, usuarios y permisos, administradores de plataforma (entidad aparte), modelo e instrucciones del asistente, conexión MCP y registro de actividad. Se publica solo en `127.0.0.1`; en el servidor se entra por túnel SSH (`ssh -L 3020:127.0.0.1:3020`). El primer administrador sale de `PLATFORM_ADMIN_EMAIL` y `PLATFORM_ADMIN_PASSWORD`.
- **Asistente por organización:** opera el sistema con los permisos de cada persona y pide confirmación antes de cambiar datos. Acepta fotos, PDF, DWG y DXF. Cada organización elige el modelo en el backoffice: el predeterminado de la plataforma (Bedrock con rol de IAM), Bedrock con clave, Anthropic, OpenAI o compatible, o Gemini. Las claves se guardan cifradas con una llave derivada de `JWT_SECRET`.
- **MCP por organización** en `<PUBLIC_BASE_URL>/mcp/<slug>`, con OAuth 2.1 por usuario (registro dinámico, PKCE y tokens rotativos): no hay claves que copiar. Las instrucciones por agente están en la app, en «Agentes MCP». `PUBLIC_BASE_URL` es la URL pública del frontend, que reenvía `/mcp`, `/oauth` y `/.well-known` al backend.
- **Escritura por MCP y por el asistente:** las herramientas que cambian datos son subir fotos, videos (MP4, MOV, WEBM) y audios (M4A, MP3, WAV, OGG), registrar evidencia con fotos y, opcionalmente, videos o audios, adjuntarlos después a una evidencia pendiente, corregir evidencia pendiente (resultado, criterios y comentario; no fotos ni banderas), confirmar o rechazar, subir documentos, cambiar el nombre o el estado de un usuario y reemplazar permisos. Cada una exige el permiso del módulo correspondiente (por ejemplo, `evidence:write` o `review:approve`), el permiso `mcp:write` (o `assistant:write`) y, por MCP, el alcance `probee:write` en el token. Todo se limita a la organización del token y nunca se pueden otorgar permisos que quien llama no tiene. **Enlace de captura (recomendado para registrar evidencias desde ChatGPT o Claude):** el agente acuerda con la persona la partida, el resultado, los criterios y el comentario, y llama a `request_capture_link`. Entrega un enlace de un solo uso (`/capturar`, vence en 30 minutos) que la persona abre en su teléfono sin iniciar sesión: toma 1 a 3 fotos con la cámara (sin galería) y, si quiere, un video, y envía. La ubicación la entrega el GPS del teléfono, no el agente ni la persona. La evidencia queda a nombre de quien pidió el enlace y con sus permisos vigentes (`evidence:write`). El token va en el fragmento de la URL (`#t=`) y en el encabezado `Authorization: Capture …`, así no queda en registros de acceso; en la base solo se guarda su hash. El agente consulta el resultado con `get_capture_status`. Desde ChatGPT, `upload_media` recibe el adjunto como archivo (`openai/fileParams`): ChatGPT entrega un enlace temporal y el servidor lo descarga, solo por https y desde IP públicas. Otros agentes pueden enviarlo en base64. Los límites son 10 MB por foto, 40 MB por video, 15 MB por audio y 5 videos o audios por evidencia. Los videos y audios se muestran en la pantalla de revisión. **Georreferenciación:** al subir un archivo, el servidor lee su ubicación GPS y fecha de captura (EXIF en fotos; `©xyz` e ISO 6709 en MP4, MOV y M4A). Por MCP y por el asistente, la ubicación y la hora salen **solo** de esos metadatos: las herramientas no aceptan coordenadas escritas, para que ni el agente ni la persona las puedan falsear. Si el archivo no trae GPS, la evidencia queda con la bandera `sin_ubicacion` y lo decide quien revisa. El portal web sigue usando el GPS del teléfono al tomar la foto. Las coordenadas (0, 0) se ignoran. Las banderas de la evidencia siguen comparando la ubicación con la obra y la fecha con el registro. Los datos de un archivo se pueden editar, por eso no se tratan como prueba. `upload_media` informa si el archivo trae GPS. La geocerca es el círculo alrededor de la obra (en la demo, 150 m): fuera de ella la evidencia queda con `fuera_de_zona`. Solo quien registró la evidencia, o quien puede revisar, puede adjuntarle archivos mientras está pendiente. No existe una herramienta para crear usuarios ni cambiar contraseñas.
- **Crear proyectos por MCP y por el asistente:** `create_project` crea una obra en borrador con nombre y, opcionalmente, dirección y fechas planificadas. Exige `plan:write` de la organización (igual que el portal; un `plan:write` que alguien tenga solo en una obra no alcanza) y, por MCP, `mcp:write` y el alcance `probee:write`. Las partidas, la geocerca y la activación se completan en el portal; en borrador el proyecto no acepta evidencias.
- **Geocerca desde la dirección:** al crear, editar o importar un proyecto, su dirección se ubica en el mapa con OpenStreetMap (Nominatim) y ahí se centra la geocerca (radio de 150 m). Solo se acepta una ubicación con precisión de calle o mejor; una comuna sola no basta. Sin ubicar, el proyecto no se puede activar, y un proyecto activo no puede quedar con una dirección que no se encuentra. Si la obra no está ubicada, las fotos con GPS quedan con la bandera `sin_geocerca` (en vez de `fuera_de_zona`). Cuando la geocerca cambia, se recalculan las banderas de ubicación de las evidencias del proyecto. Para corregir proyectos ya existentes: `python -m src.commands.locate_projects_from_address` (vista previa) y `--apply` para guardar. Se configura con `GEOCODER_URL` (vacío lo apaga) y `GEOCODER_COUNTRY_CODES` (por defecto `cl`).
- **Registro de actividad por usuario** de todo lo que se hace en la web, con el asistente y por MCP. Cada respuesta del asistente deja además el consumo de tokens y un costo estimado: cantidad (Q) por precio de lista por millón de tokens (P), por separado para entrada y salida. Las tarifas están en `probee_backend/src/shared/constants/llm_pricing_constants.py` (a diciembre de 2026) y son una estimación: sin descuentos por caché ni impuestos, y los modelos sin tarifa solo muestran la cantidad. El consumo de un agente MCP externo no se mide, porque lo paga quien lo opera.

## Despliegue

Los dos repositorios se instalan en una instancia EC2 y cada uno se levanta con su propio `docker-compose.yml`.

- **Perfiles de Compose** con `COMPOSE_PROFILES`: `local` levanta LocalStack (S3 de desarrollo) y `prod` levanta Caddy con HTTPS automático.
- En producción solo Caddy publica puertos (80 y 443) y apunta únicamente al frontend. Backend y base de datos no se exponen.
- Las fotos van a un bucket S3 real con rol de IAM de la instancia, sin llaves en el `.env`.
- El subdominio vive en Route 53 con un registro A hacia una IP elástica.

### Cómo desplegar a la demo
Servidor: EC2 Ubuntu en `18.207.124.240`, usuario `ubuntu`, llave `~/.ssh/dde-probee-stg.pem` (la llave no está en el repo; hay que pedirla al equipo). Se despliega siempre desde `main`, ya mergeado y subido.

```bash
git checkout main && git pull
scripts/deploy.sh                       # usa los valores de arriba
DEPLOY_PEM=/otra/ruta.pem scripts/deploy.sh   # si la llave está en otra ruta
```

El script despliega el commit actual (`HEAD`, sin cambios sin commitear) y hace lo siguiente:

1. Respalda en el servidor los tres `.env` y la base de datos (`pg_dump`) en `~/backups/<fecha-hora>/`.
2. Copia el código exportado de git a `~/probee/` con `rsync --delete`. No toca los `.env`, `storage/` ni `logs/` del servidor, que no están en git.
3. Reconstruye y levanta `probee_backend`, `probee_frontend` y `probee_backoffice` con `docker compose --env-file .env -f docker/docker-compose.yml up -d --build`. El backend aplica las migraciones de Alembic al arrancar.
4. Espera a que los contenedores queden `healthy` y falla si alguno no lo está.

Notas:
- En el servidor no hay repositorio git: `~/probee/` es solo una copia del código.
- Los `.env` de producción viven solo en el servidor. Si se agrega una variable nueva, hay que añadirla ahí a mano antes de desplegar.
- Los tres compose comparten el nombre de proyecto `probee`, por eso Compose avisa de «orphan containers». Es normal: nunca uses `--remove-orphans`, porque borraría los otros servicios.
- Para volver atrás: despliega el commit anterior (`git checkout <commit> && scripts/deploy.sh`). Si hubo una migración, restaura además `db.dump` con `pg_restore` desde el respaldo.
- El backoffice solo escucha en `127.0.0.1`: se entra con `ssh -i ~/.ssh/dde-probee-stg.pem -L 3020:127.0.0.1:3020 ubuntu@18.207.124.240`.
- Verificación rápida: `https://18-207-124-240.sslip.io` debe responder 200 y `docker ps` en el servidor debe mostrar todo `healthy`.

## Accesibilidad y diseño

- Mobile first desde 360 px, texto de 16 px o más y botones de 48 px o más.
- El color nunca es el único indicador: cada estado lleva también una palabra.
- Estados vacío, de carga y de error en cada pantalla.
- Navegación inferior en celular y barra lateral en escritorio.

## Decisiones de diseño

Las decisiones acordadas, con su fecha, están en [`docs/probee-mvp.md`](docs/probee-mvp.md#decisiones). Las más importantes:

- Reglas en código determinista, sin modelos de lenguaje en el camino de decisión.
- Código, base de datos y API en inglés. Textos de interfaz y valores de datos en español.
- La fecha de verificación y los cálculos usan una fecha simulada para que la demo se comporte igual cualquier día.

## Cumplimiento de las bases del Hack CChC 2026

- **Trabajo hecho durante el evento.** El historial de este repositorio parte el 18 de diciembre de 2026, después de la apertura del concurso. No se reutiliza ningún producto previo del equipo.
- **Uso de inteligencia artificial.** El equipo usó asistentes de IA (Claude Code) para programar, documentar y revisar. Las decisiones técnicas son del equipo, que responde por ellas. Ningún modelo participa en las decisiones del producto.
- **Componentes de terceros.** Solo software open source y servicios usados bajo sus licencias: Next.js, React, Tailwind CSS, Recharts, Three.js, FastAPI, SQLAlchemy, PostgreSQL y otros listados en `package.json` y `requirements.txt`. Las fuentes (Inter) y los íconos (Lucide) también son abiertos.
- **Datos.** Todos los datos son sintéticos y las fotos de la semilla son imágenes de relleno. No hay datos personales reales.
- **Propiedad intelectual.** Según las bases, la propiedad de lo desarrollado sigue siendo del equipo, y los repositorios del concurso son públicos. Por eso se usa la licencia MIT.

## Cómo contribuir

1. Crea una rama por desarrollo desde `main`: `feature/<desarrollo>`.
2. Usa [Conventional Commits](https://www.conventionalcommits.org/es/) (`feat(plan): ...`, `fix(layout): ...`).
3. Abre un pull request. Las pruebas del backend y del frontend deben pasar.
4. Todo el texto visible va en español neutro simple. El código va en inglés.

## Equipo

**PlanOK**, Hack 2026 CChC, track *Agentes para la cadena de valor*.

| Integrante |
|---|
| Daniel Duarte |
| Nicolas Gfell |
| Gustavo Gutierrez |

## Licencia

Distribuido bajo la licencia [MIT](LICENSE).
