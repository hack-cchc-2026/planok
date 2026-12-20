<div align="center">

# Probee

**Verifica el avance de una obra con fotos geolocalizadas. Las reglas son código, la decisión es de una persona.**

[![Hack CChC 2026](https://img.shields.io/badge/Hack%20CChC-2026-0B2545)](#)
[![Track](https://img.shields.io/badge/track-Agentes%20para%20la%20cadena%20de%20valor-2563EB)](#)
[![Backend](https://img.shields.io/badge/backend-FastAPI%20%C2%B7%20PostgreSQL-009688)](probee_backend)
[![Frontend](https://img.shields.io/badge/frontend-Next.js%2015%20%C2%B7%20React%2019-000000)](probee_frontend)
[![Estado](https://img.shields.io/badge/estado-MVP%20en%20desarrollo-F59E0B)](#estado-y-hoja-de-ruta)

Equipo **PlanOK** · Hack 2026 CChC · 18 al 20 de diciembre de 2026

**[Ver demo en vivo](https://18-207-124-240.sslip.io)**

[El problema](#el-problema) · [La solución](#la-solución) · [Qué hace](#qué-hace-probee) · [Quién participa](#quién-participa-y-qué-ve-cada-uno) · [Cómo funciona](#cómo-funciona) · [Arquitectura](#arquitectura) · [Empezar](#empezar-en-local) · [Hoja de ruta](#estado-y-hoja-de-ruta)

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

**Casos de prueba:** un auditorio tratado como obra en construcción, con 5 recintos y 15 partidas y errores sembrados a propósito para demostrar cada control, y el Edificio Mirador Los Aromos, que se carga desde su ficha, presupuesto, Carta Gantt y planos de ejemplo (113 partidas).

## Qué hace Probee

**Proyectos**
- Varios proyectos por organización, con un selector en la barra superior y la pantalla «Proyectos».
- Cada proyecto tiene una fecha de corte (si no tiene, se usa la fecha de hoy) y un estado: borrador, activo o archivado. Un proyecto archivado no acepta evidencias.
- «Nuevo proyecto» crea un borrador con nombre y, si se quiere, dirección y fechas.
- La geocerca se ubica sola desde la dirección (OpenStreetMap). Sin ubicar, el proyecto no se puede activar (#26).

**Importación de un proyecto**
- «Cargar documentos» recibe la ficha, el presupuesto y la Carta Gantt en Excel, que se leen con código, sin modelo.
- El presupuesto y la Gantt también pueden venir en PDF: los lee el modelo de la organización y cada dato queda marcado con su página.
- La propuesta se revisa en 4 pasos (documentos, proyecto y contrato, partidas y advertencias). Las partidas salen de la Gantt, con pesos por capítulo y duración que suman 100 %. Una persona la confirma y activa el proyecto.
- También acepta el plano y las láminas de especialidad. Al guardar, arma la lámina, propone los recintos y ubica cada partida en su recinto (#27).

**Planos**
- Láminas desde DXF (de preferencia), PDF o imagen, con pestañas por lámina, selector de piso, zoom y recintos.
- Capas de especialidad (eléctrica, sanitaria, estructura u otra) que se prenden y apagan encima de la planta.
- Un proyecto sin láminas muestra el plano genérico.

**Criterios de calidad**
- Se proponen desde las capas de especialidad de las láminas, con reglas y, si la organización tiene asistente, con el modelo. Una persona los acepta, edita o descarta en «Criterios».
- «Criterios de calidad con IA» los pide al modelo para las partidas de pago sin criterios, sin necesitar planos. Quedan marcados «Sugerido por IA».

**Evidencias y revisión**
- Evidencias con 1 a 3 fotos geolocalizadas y, si se quiere, videos o audios.
- El servidor calcula las banderas (foto repetida, fuera de zona, foto antigua, sin ubicación y sin geocerca). Una bandera no bloquea: destaca la evidencia en «Revisión».
- Enlace de captura de un solo uso para registrar desde el teléfono cuando la pide un agente.
- Quien revisa confirma o rechaza (el rechazo exige motivo) y puede confirmar con otro resultado distinto del que declaró el auditor (#25).

**Estado de pago**
- Por línea: contratado, avance declarado por la constructora, avance verificado con evidencias, acumulado y período.
- Ciclo: preparar, recalcular, cambiar el declarado de una línea y enviar (`budget:write`), y aprobar u observar con comentario (`budget:approve`).
- Versión A4 para imprimir, con quién preparó, envió y revisó, y su empresa.
- Los montos solo se ven con `budget:read`. Sin ese permiso no aparece «Estados de pago» y el resto de la app muestra solo porcentajes.

**Permisos por obra y empresas**
- Lo que una persona puede hacer en un proyecto es la suma de sus permisos de organización y los que tiene en ese proyecto.
- Cada persona tiene una empresa, que aparece junto a su nombre en cada evidencia, revisión y estado de pago.
- Una obra donde la persona no tiene ningún permiso no existe para ella: responde 404, también por el asistente, MCP y el enlace de captura.
- «Personas», en la tarjeta de cada proyecto, muestra quién participa en la obra y permite agregar personas, cambiar sus permisos en esa obra o quitarlas.

**Asistente, MCP y actividad**
- El asistente de la organización y los agentes externos por MCP usan las mismas herramientas y los mismos permisos por obra que la web.
- `create_project` crea un proyecto en borrador. Exige `plan:write` de la organización.
- «Actividad» registra lo que cada persona hace en la web, con el asistente y por MCP.

## Quién participa y qué ve cada uno

Una obra reúne a varias organizaciones que hoy trabajan por separado. En Probee comparten el **avance verificado**, las **evidencias** que lo respaldan y los **estados de pago**, y cada una ve solo lo que le corresponde. La tabla usa los usuarios de ejemplo de la organización `demo`.

| Organización o rol | Usuario demo | Qué hace | Qué no ve o no puede hacer |
|---|---|---|---|
| Inmobiliaria o mandante | Marta Mandante (`mandante@`, Inmobiliaria demo) | Ve el plano, el panel, el informe y los montos de todas las obras de la organización. Aprueba u observa los estados de pago. | No registra ni revisa evidencias, y no prepara estados de pago. |
| Constructora | Carla Constructora (`constructora@`, Constructora demo) | Solo en el Auditorio: ve el plano y el panel, registra evidencias y puede preparar estados de pago (el Auditorio de ejemplo no trae presupuesto, así que ahí todavía no hay uno que preparar). | No ve las otras obras (responden 404). No revisa evidencias ni aprueba pagos. |
| Inspección técnica | Iván Inspector (`inspector@`, Inspección técnica demo) | Solo en el Auditorio: ve el plano, las evidencias, el panel y el informe, y confirma o rechaza evidencias. | No ve montos ni «Estados de pago», ni las otras obras. |
| Revisor | Roberto Revisor (`revisor@`, Probee demo) | Confirma o rechaza evidencias en todas las obras y ve el panel y el informe. | No ve montos ni estados de pago. |
| Auditor | Daniela Auditora (`auditor@`, Probee demo) | Registra evidencias en terreno en todas las obras y ve el plano y el panel. | No revisa, no ve el informe ni los montos. |
| Administración | Administración Demo (`admin@`, Probee demo) | Todo: proyectos, importación, criterios, evidencias, revisión, estados de pago, personas y permisos. | Nada queda fuera. |

Todos usan la contraseña de `DEMO_USER_PASSWORD`. Carla e Iván no tienen asistente ni MCP; los demás sí, con escritura salvo Marta.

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

Cada persona ingresa con la organización (su slug), su correo y su contraseña, y recibe un token JWT. No hay roles fijos: cada persona tiene permisos por módulo (ver, registrar y aprobar), los de la organización valen en todas las obras y se pueden sumar permisos en una obra en particular. El backend hace cumplir los permisos en cada ruta y la web solo muestra lo que la persona puede usar. Los antiguos roles (auditor, revisor y mandante) quedan como usuarios de ejemplo; ver [Quién participa y qué ve cada uno](#quién-participa-y-qué-ve-cada-uno).

### Controles automáticos

El servidor calcula las banderas al guardar y no confía en lo que envía el cliente. Una bandera **no bloquea** el guardado: deja la evidencia pendiente y la destaca en Revisión.

| Bandera | Se activa cuando |
|---|---|
| `foto_repetida` | Otra evidencia tiene la misma huella SHA-256 o una huella perceptual (dHash) casi idéntica. Se marca la posterior. |
| `fuera_de_zona` | La distancia (Haversine) al centro de la obra supera el radio de la geocerca, 150 m por defecto. |
| `foto_antigua` | Pasaron más de 24 h entre la captura y el registro. |
| `sin_ubicacion` | La foto no trae latitud o longitud. |
| `sin_geocerca` | La foto trae ubicación, pero la obra aún no está ubicada en el mapa, así que no se puede saber si se tomó en la obra. |

### Estado de cada partida

Se **calcula siempre, nunca se guarda**, y se evalúa en este orden:

`cumplida` → `atrasada` → `observada` → `en_revision` → `pendiente`

Una partida vencida que no está cumplida queda `atrasada` aunque tenga evidencia pendiente u observada. Esa información va como etiqueta secundaria (`statusNotes`: `en_revision`, `observada`) y la interfaz la muestra como «Atrasada · en revisión».

- **Avance real** = suma de los pesos de las partidas cumplidas.
- **Avance planificado** = suma de los pesos de las partidas con fecha de plan igual o anterior a la fecha de corte del proyecto (o a hoy, si no tiene).
- **Desviación** = real menos plan, en puntos y en días ponderados por peso.

Con los datos de ejemplo: plan **59 %**, real **27 %**, desviación de **−32 puntos** y **1,2 días**.

Las reglas completas (RN-1 a RN-9) están en [`docs/probee-mvp.md`](docs/probee-mvp.md).

## Probee como agente: las cinco preguntas

Las bases piden que toda solución responda cinco preguntas. Esta es la respuesta de Probee.

| Pregunta | Respuesta |
|---|---|
| **¿Quién es su dueño?** | El revisor de la obra (oficina técnica o jefatura de obra). Él responde por cada evidencia que confirma o rechaza. |
| **¿Cuándo actúa?** | Cada vez que un auditor registra una evidencia: calcula huellas, banderas, estado de la partida y desviación al instante. También cuando se carga un proyecto (propone partidas, pesos, recintos y criterios) y cuando se prepara un estado de pago. |
| **¿Hasta dónde llega sola?** | Calcula, señala y propone. No confirma ni rechaza evidencias, no activa proyectos ni aprueba estados de pago, y una evidencia sin confirmar no cuenta como avance. |
| **¿Cómo se corrige?** | El revisor rechaza con un motivo y la evidencia deja de ser vigente. Las reglas son código visible y probado, no un modelo opaco. |
| **¿Qué necesita para funcionar en una empresa real?** | Ya existen el login por organización, los permisos por módulo y por obra, varios proyectos y la importación del plano, el presupuesto y la Gantt. Falta un piloto con auditores e inspección en terreno, el almacenamiento de archivos de la empresa (S3 propio), cuentas de servicio para conectar otros sistemas sin una persona y avisos (webhooks) hacia ellos. |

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
        S3[(Archivos<br/>disco o S3)]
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
| Backoffice | Next.js 15, React 19, TypeScript, Tailwind CSS, Vitest |
| Datos | PostgreSQL con pgvector. Archivos en disco (`STORAGE_BACKEND=local`, lo que usa la demo); el backend también admite S3 (`STORAGE_BACKEND=s3`; LocalStack en local) |
| Modelos | Asistente por organización: Amazon Bedrock, Anthropic, OpenAI o compatible, o Gemini |
| Infraestructura | Docker Compose por repositorio, una instancia de Amazon Lightsail con Caddy (HTTPS automático con Let's Encrypt) y dominio de sslip.io |

### Estructura del repositorio

```
planok/
├── probee_backend/       API, modelo de datos, migraciones, semilla y reglas de negocio
│   ├── src/modules/      project · project_import · plan_sheet · criteria · evidence · capture
│   │                     dashboard · report · payment · tenant · tenant_user · auth · platform_admin
│   │                     assistant · agent_tools · mcp · oauth · activity · stored_file · seed · health
│   ├── src/shared/       enums, schemas, constantes y helpers puros de reglas
│   ├── alembic/          migraciones versionadas (001 a 017)
│   └── seed/             datos de ejemplo del auditorio
├── probee_frontend/      interfaz web
│   └── src/modules/      plan · projects · project-import · project-people · criteria · audit · capture
│                         review · dashboard · report · payments · assistant · connections · activity · session
├── probee_backoffice/    backoffice de plataforma: organizaciones, usuarios, administradores, modelo y MCP
├── docs/                 especificación y decisiones (probee-mvp.md)
├── scripts/              despliegue (deploy.sh)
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

Prefijo `/api/v1`. Salvo `/health` y `/auth/login`, cada ruta pide el token del login en `Authorization: Bearer <token>` y el permiso del módulo. La lista completa, con sus esquemas, está en la documentación interactiva de FastAPI en `/docs` (en local, `http://localhost:8010/docs`).

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/health` | Verificación de salud. |
| `POST` | `/auth/login` | Ingreso con `tenantSlug`, `email` y `password`; devuelve `accessToken`. `GET /auth/me` da el perfil con sus permisos. |
| `GET`, `POST` | `/projects` | Proyectos que la persona puede ver; crear un borrador (`plan:write` de la organización). |
| `GET`, `PATCH` | `/projects/{id}` | Proyecto con recintos y partidas; editar, activar o archivar. |
| `POST` | `/projects/{id}/imports`, `/imports/apply`, `/imports/arrange-plan` y `GET /imports/proposal` | Subir los documentos, ver la propuesta, aplicarla y armar el plano. |
| `GET`, `POST` | `/projects/{id}/sheets` (y `/layers`, `/zones`) | Láminas, capas de especialidad y recintos. |
| `GET`, `POST` | `/projects/{id}/criteria-proposals` (y `/accept`, `/discard`) · `POST /projects/{id}/quality-criteria` | Criterios propuestos desde las láminas o con IA. |
| `GET`, `POST` | `/projects/{id}/evidences` | Evidencias con filtros; registrar una (multipart, 1 a 3 fotos). |
| `PATCH` | `/projects/{id}/evidences/{evidenceId}` | Confirmar (con otro resultado, si corresponde) o rechazar con motivo. |
| `GET` | `/projects/{id}/dashboard` | Avance real y planificado, desviación, curva y atrasadas. |
| `GET` | `/projects/{id}/report` | Datos del informe imprimible. |
| `GET`, `POST` | `/projects/{id}/payment-statements` y `/{n}` (y `/recalculate`, `/submit`, `/approve`, `/observe`, `PATCH /lines/{workItemId}`) | Estados de pago. |
| `GET`, `POST` | `/documents` (`GET` acepta `?projectId=`) | Documentos y planos de la organización. |
| `GET` | `/projects/{id}/members` · `PUT /users/{id}/projects/{projectId}/permissions` · `DELETE /projects/{id}/members/{userId}` | Personas de un proyecto y sus permisos en esa obra. |
| `GET`, `POST`, `PATCH`, `PUT` | `/users` (y `/{id}`, `/{id}/permissions`) | Usuarios de la organización y sus permisos de organización. |
| `GET` | `/activity` | Registro de actividad. |
| `POST` | `/seed/reset` | Restablece el auditorio de ejemplo. Responde 404 salvo con `ENABLE_DEMO_RESET=true`; con el flag activo exige `plan:approve` y queda en la actividad. |

Las rutas antiguas sin proyecto (`/projects/current`, `/evidences`, `/dashboard`, `/report`) siguen como alias del primer proyecto activo. Los errores responden con `{ "error": "..." }` y un mensaje en español: `400` si los datos no sirven, `401` sin token o con un token vencido, `403` sin el permiso, `404` si el proyecto no existe para la persona y `409` si el proyecto está archivado.

## Pruebas y calidad

```bash
# Backend (las pruebas de integración necesitan un Postgres cuya base termine en _test)
cd probee_backend
pip install -r requirements-dev.txt
INTEGRATION_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/probee_test pytest

# Frontend y backoffice (lo mismo en cada carpeta)
cd probee_frontend
pnpm install
pnpm test          # Vitest
pnpm typecheck     # TypeScript estricto
pnpm lint          # ESLint
```

Al 20 de diciembre de 2026 pasan **673 pruebas del backend**, **319 del frontend** y **11 del backoffice**.

| Área | Qué cubren |
|---|---|
| Reglas | Estado de cada partida, avance, desviación, banderas, Haversine, huellas de fotos, pesos en puntos base y cálculo del estado de pago, como helpers puros. |
| Semilla | Panel con plan 59 %, real 27 %, desviación de −32 puntos y 1,2 días; el estado de cada una de las 15 partidas y las banderas sembradas. |
| Importación | Lectura de los Excel del Mirador Los Aromos (presupuesto y Gantt), PDF transcritos por el modelo, propuesta y aplicación. |
| Planos y criterios | DXF a imagen, recintos propuestos, capas de especialidad, ubicación de partidas y criterios propuestos. |
| Evidencias | Registro, revisión, enlace de captura, videos y audios, georreferenciación y proyectos archivados. |
| Estado de pago | Ciclo completo y montos ocultos sin `budget:read`. |
| Permisos | Organizaciones, permisos por módulo y por obra, 404 contra 403, la pantalla Personas, empresas y semilla demo. |
| Asistente y MCP | Herramientas, permisos, OAuth 2.1 y alcances. |
| Frontend y backoffice | Componentes, pantallas y fuentes de datos con Vitest. |

## Estado y hoja de ruta

| Desarrollo | Alcance | Estado |
|---|---|---|
| `probee-base` | Modelo, migraciones, semilla, reglas, lectura, Plano (2D, 3D y kanban) y Panel | Listo |
| `probee-auditar` | Captura de fotos, huellas, ubicación y registro de evidencias | Listo |
| `probee-revision` | Revisión, confirmar y rechazar | Listo |
| `multitenancy-rbac` | Organizaciones con slug, login JWT, permisos por módulo y backoffice de plataforma | Listo |
| `tenant-assistant-mcp` | Asistente por organización (Bedrock, Anthropic, OpenAI, Gemini), MCP con OAuth 2.1, documentos y planos, registro de actividad | Listo |
| `probee-informe` | Informe imprimible en dos páginas A4 | Listo |
| Bloque 0 | El atraso gana a «en revisión» y «observada»; reinicio de la demo protegido | Listo |
| Bloque 1 | Varios proyectos por organización, fecha de corte, pesos en puntos base, Nuevo proyecto y pantalla Proyectos | Listo |
| Bloque 2 | Importación de ficha, presupuesto y Gantt en Excel, en 4 pasos, y activación | Listo |
| Bloque 3 | Láminas, pisos, capas de especialidad, recintos y plano genérico | Listo |
| Bloque 4 | Estado de pago con declarado contra verificado, ciclo de aprobación y versión A4 | Listo |
| Bloque 5 | Criterios de revisión propuestos desde las especialidades | Listo |
| Bloque 6 | Presupuesto y Gantt en PDF leídos por el modelo | Listo |
| Bloque 7 | Permisos por proyecto, empresas, 404 en obras ajenas y pantalla Personas | Listo |
| PR del equipo | Enlace de captura por MCP (#16, #18, #19), `create_project` por MCP y asistente (#22), revisión con otro resultado (#25), geocerca desde la dirección (#26), plano, especialidades y criterios con IA al cargar el proyecto (#27) | Listo |
| Despliegue | Amazon Lightsail con Caddy y HTTPS automático, dominio de sslip.io | Listo |
| Bloque 8 | Programa propuesto cuando no hay Gantt: el modelo propone actividades y rendimientos y el código calcula las fechas | Pendiente |
| Integraciones | Cuentas de servicio o API keys por organización, y webhooks para avisar a otros sistemas | Pendiente |

**Fuera del MVP:** modo sin conexión y notificaciones.

## Demo en vivo

La versión desplegada está en [18-207-124-240.sslip.io](https://18-207-124-240.sslip.io). Se ingresa con la organización `demo` y un usuario de ejemplo (pide la contraseña al equipo).

## Organizaciones, permisos, asistente y MCP

- **Organizaciones (multitenencia):** cada una se identifica por un slug que se escribe al ingresar, con sus propios datos, módulos y usuarios en una base compartida (`tenant_id`).
- **Permisos por módulo (RBAC):** plano, auditar, revisión, panel, informe, presupuesto y pagos, usuarios, asistente y MCP, con las acciones ver, registrar y aprobar. Los antiguos roles quedan como usuarios de ejemplo de la organización `demo` (`admin@`, `auditor@`, `revisor@` y `mandante@demo.probee.cl`, contraseña `DEMO_USER_PASSWORD`).
- **Permisos por obra y empresas:** además de los permisos de organización, que valen en todas las obras, una persona puede tener permisos en un proyecto en particular (plano, auditar, revisión, panel, informe y presupuesto). Lo que vale en una obra es la suma de ambos. Una obra sin ningún permiso responde 404. Cada persona tiene una empresa, que se muestra junto a su nombre. La semilla agrega `constructora@demo.probee.cl` (Carla Constructora, Constructora demo) e `inspector@demo.probee.cl` (Iván Inspector, Inspección técnica demo), sin permisos de organización y con permisos solo en el Auditorio; el reinicio de la demo los deja como en la semilla. Los permisos por obra se cambian en «Personas», en la tarjeta de cada proyecto.
- **Backoffice de plataforma** (`probee_backoffice/`): organizaciones, módulos, usuarios y permisos, administradores de plataforma (entidad aparte), modelo e instrucciones del asistente, conexión MCP y registro de actividad. Se publica solo en `127.0.0.1`; en el servidor se entra por túnel SSH (`ssh -L 3020:127.0.0.1:3020`). El primer administrador sale de `PLATFORM_ADMIN_EMAIL` y `PLATFORM_ADMIN_PASSWORD`.
- **Asistente por organización:** opera el sistema con los permisos de cada persona y pide confirmación antes de cambiar datos. Acepta fotos, PDF, DWG y DXF. Cada organización elige el modelo en el backoffice: el predeterminado de la plataforma (Bedrock con rol de IAM), Bedrock con clave, Anthropic, OpenAI o compatible, o Gemini. Las claves se guardan cifradas con una llave derivada de `JWT_SECRET`.
- **MCP por organización** en `<PUBLIC_BASE_URL>/mcp/<slug>`, con OAuth 2.1 por usuario (registro dinámico, PKCE y tokens rotativos): no hay claves que copiar. Las instrucciones por agente están en la app, en «Agentes MCP». `PUBLIC_BASE_URL` es la URL pública del frontend, que reenvía `/mcp`, `/oauth` y `/.well-known` al backend.
- **Escritura por MCP y por el asistente:** las herramientas que cambian datos son subir fotos, videos (MP4, MOV, WEBM) y audios (M4A, MP3, WAV, OGG), registrar evidencia con fotos y, opcionalmente, videos o audios, adjuntarlos después a una evidencia pendiente, corregir evidencia pendiente (resultado, criterios y comentario; no fotos ni banderas), confirmar o rechazar, subir documentos, preparar, recalcular, enviar, aprobar u observar estados de pago y cambiar su avance declarado, crear proyectos, cambiar el nombre o el estado de un usuario y reemplazar permisos. Cada una exige el permiso del módulo correspondiente (por ejemplo, `evidence:write` o `review:approve`), el permiso `mcp:write` (o `assistant:write`) y, por MCP, el alcance `probee:write` en el token. Todo se limita a la organización del token y nunca se pueden otorgar permisos que quien llama no tiene. **Enlace de captura (recomendado para registrar evidencias desde ChatGPT o Claude):** el agente acuerda con la persona la partida, el resultado, los criterios y el comentario, y llama a `request_capture_link`. Entrega un enlace de un solo uso (`/capturar`, vence en 30 minutos) que la persona abre en su teléfono sin iniciar sesión: toma 1 a 3 fotos con la cámara (sin galería) y, si quiere, un video, y envía. La ubicación la entrega el GPS del teléfono, no el agente ni la persona. La evidencia queda a nombre de quien pidió el enlace y con sus permisos vigentes (`evidence:write`). El token va en el fragmento de la URL (`#t=`) y en el encabezado `Authorization: Capture …`, así no queda en registros de acceso; en la base solo se guarda su hash. El agente consulta el resultado con `get_capture_status`. Desde ChatGPT, `upload_media` recibe el adjunto como archivo (`openai/fileParams`): ChatGPT entrega un enlace temporal y el servidor lo descarga, solo por https y desde IP públicas. Otros agentes pueden enviarlo en base64. Los límites son 10 MB por foto, 40 MB por video, 15 MB por audio y 5 videos o audios por evidencia. Los videos y audios se muestran en la pantalla de revisión. **Georreferenciación:** al subir un archivo, el servidor lee su ubicación GPS y fecha de captura (EXIF en fotos; `©xyz` e ISO 6709 en MP4, MOV y M4A). Por MCP y por el asistente, la ubicación y la hora salen **solo** de esos metadatos: las herramientas no aceptan coordenadas escritas, para que ni el agente ni la persona las puedan falsear. Si el archivo no trae GPS, la evidencia queda con la bandera `sin_ubicacion` y lo decide quien revisa. El portal web sigue usando el GPS del teléfono al tomar la foto. Las coordenadas (0, 0) se ignoran. Las banderas de la evidencia siguen comparando la ubicación con la obra y la fecha con el registro. Los datos de un archivo se pueden editar, por eso no se tratan como prueba. `upload_media` informa si el archivo trae GPS. La geocerca es el círculo alrededor de la obra (en la demo, 150 m): fuera de ella la evidencia queda con `fuera_de_zona`. Solo quien registró la evidencia, o quien puede revisar, puede adjuntarle archivos mientras está pendiente. No existe una herramienta para crear usuarios ni cambiar contraseñas.
- **Crear proyectos por MCP y por el asistente:** `create_project` crea una obra en borrador con nombre y, opcionalmente, dirección y fechas planificadas. Exige `plan:write` de la organización (igual que el portal; un `plan:write` que alguien tenga solo en una obra no alcanza) y, por MCP, `mcp:write` y el alcance `probee:write`. Las partidas, la geocerca y la activación se completan en el portal; en borrador el proyecto no acepta evidencias.
- **Geocerca desde la dirección:** al crear, editar o importar un proyecto, su dirección se ubica en el mapa con OpenStreetMap (Nominatim) y ahí se centra la geocerca (radio de 150 m). Solo se acepta una ubicación con precisión de calle o mejor; una comuna sola no basta. Sin ubicar, el proyecto no se puede activar, y un proyecto activo no puede quedar con una dirección que no se encuentra. Si la obra no está ubicada, las fotos con GPS quedan con la bandera `sin_geocerca` (en vez de `fuera_de_zona`). Cuando la geocerca cambia, se recalculan las banderas de ubicación de las evidencias del proyecto. Para corregir proyectos ya existentes: `python -m src.commands.locate_projects_from_address` (vista previa) y `--apply` para guardar. Se configura con `GEOCODER_URL` (vacío lo apaga) y `GEOCODER_COUNTRY_CODES` (por defecto `cl`).
- **Registro de actividad por usuario** de todo lo que se hace en la web, con el asistente y por MCP. Cada respuesta del asistente deja además el consumo de tokens y un costo estimado: cantidad (Q) por precio de lista por millón de tokens (P), por separado para entrada y salida. Las tarifas están en `probee_backend/src/shared/constants/llm_pricing_constants.py` (a diciembre de 2026) y son una estimación: sin descuentos por caché ni impuestos, y los modelos sin tarifa solo muestran la cantidad. El consumo de un agente MCP externo no se mide, porque lo paga quien lo opera.

## Cómo otro sistema o agente ingresa datos

Hay dos caminos. Los dos actúan **a nombre de una persona de la organización** y con sus permisos en cada obra, así que todo queda en la Actividad y nadie puede hacer más de lo que esa persona puede.

### Agentes de IA por MCP (Claude, ChatGPT u otros)

- Cada organización tiene su servidor MCP en `<PUBLIC_BASE_URL>/mcp/<slug>` (en la demo, `https://18-207-124-240.sslip.io/mcp/demo`). Las instrucciones para conectar cada agente están en la app, en «Agentes MCP».
- El acceso usa **OAuth 2.1** con `authorization_code`, PKCE S256 obligatorio y `refresh_token`. El agente se registra solo (registro dinámico), una persona entra una vez con su organización, correo y contraseña y autoriza, y desde ahí el agente actúa a su nombre. El token dura 60 minutos y se renueva con un token de renovación rotativo de 30 días; las conexiones se pueden revocar en «Agentes MCP».
- Alcances: `probee:read` para consultar y `probee:write` para cambiar datos. Además, la persona necesita `mcp:read` para conectarse y `mcp:write` para escribir. Si un agente con solo `probee:read` intenta escribir, el servidor responde `403 insufficient_scope` para que pida el alcance de escritura.
- En cada herramienta valen los permisos de la persona en esa obra: sin ningún permiso, el proyecto no existe (404), y sin el permiso de la acción, la herramienta responde que no tiene permiso.
- Herramientas que cambian datos:
  - Evidencias y medios: `upload_media`, `create_evidence`, `request_capture_link` (enlace de captura para el teléfono, la forma recomendada), `update_evidence` y `attach_evidence_media` (`evidence:write`).
  - Revisión: `review_evidence` (`review:approve`).
  - Documentos: `upload_document` (`plan:write`).
  - Estados de pago: `prepare_payment_statement`, `recalculate_payment_statement`, `update_declared_progress` y `submit_payment_statement` (`budget:write`), y `approve_payment_statement` y `observe_payment_statement` (`budget:approve`).
  - Proyectos: `create_project` (`plan:write` de la organización).
  - Usuarios: `update_user` y `update_user_permissions` (`users:write`). No hay herramienta para crear usuarios ni cambiar contraseñas.
- Cada llamada queda en la Actividad como «Agente MCP: <herramienta>», con su resultado, también los intentos sin permiso.

### Otros sistemas (ERP, sistema de pagos o BIM) por la API REST

- La API está en `/api/v1` y se usa con el token JWT que entrega el login de un usuario de la organización (`POST /api/v1/auth/login`). El token dura lo que diga `JWT_EXPIRES_MINUTES` (480 minutos en `.env.example`). En el servidor, la API se alcanza por el frontend en `<PUBLIC_BASE_URL>/api/...`, que reenvía a `/api/v1/...`.
- La documentación interactiva de FastAPI está en `/docs` del backend (en local, `http://localhost:8010/docs`).

```bash
API=http://localhost:8010/api/v1

# 1. Ingresar con un usuario de la organización
TOKEN=$(curl -s -X POST "$API/auth/login" -H "Content-Type: application/json" \
  -d '{"tenantSlug":"demo","email":"integracion@demo.probee.cl","password":"..."}' | jq -r .accessToken)

# 2. Ver los proyectos que ese usuario puede ver
curl -s "$API/projects" -H "Authorization: Bearer $TOKEN"

# 3. Subir un documento (JPG, PNG, WEBP, GIF, PDF, DWG o DXF; hasta 25 MB)
curl -s -X POST "$API/documents" -H "Authorization: Bearer $TOKEN" \
  -F "file=@acta-de-recepcion.pdf" -F "description=Acta de recepción piso 3"
```

Para registrar una evidencia, `POST /api/v1/projects/{id}/evidences` recibe un formulario multipart con `workItemId`, `result`, `criteriaMet`, `comment`, `photosMeta` y de 1 a 3 `photos`. El detalle está en `/docs`.

### Lo que todavía no existe

- No hay API keys, cuentas de servicio ni el grant `client_credentials`: el OAuth solo acepta `authorization_code` y `refresh_token`, y la API REST solo acepta el token de una persona.
- Por eso, hoy un sistema sin persona tiene que usar un **usuario dedicado** de la organización (por ejemplo `integracion@`), con solo los permisos que necesita y solo en sus obras, que se dan en «Personas».
- Tampoco hay webhooks para avisar a otros sistemas. Ambas cosas están en la [hoja de ruta](#estado-y-hoja-de-ruta).

## Despliegue

El backend, el frontend y el backoffice se instalan en una instancia de Amazon Lightsail y cada uno se levanta con su propio `docker-compose.yml`.

- **Perfiles de Compose** con `COMPOSE_PROFILES`: `local` levanta LocalStack (S3 de desarrollo) y `prod` levanta Caddy.
- **HTTPS:** lo hace Caddy dentro de la misma instancia. Pide y renueva solo el certificado de Let's Encrypt para `PUBLIC_DOMAIN`. No hay balanceador ni certificado de AWS; el firewall de Lightsail solo debe abrir los puertos 80 y 443.
- En producción solo Caddy publica puertos (80 y 443) y apunta únicamente al frontend. Backend y base de datos no se exponen; la API llega por el frontend en `/api/...`, y `/mcp`, `/oauth` y `/.well-known` se reenvían al backend.
- **Archivos:** la demo guarda las fotos, videos, audios, documentos y planos en el disco de la instancia, en el volumen de Docker `probee_storage_data` (`STORAGE_BACKEND=local`). El backend también puede usar un bucket S3 (`STORAGE_BACKEND=s3`, con el rol de IAM de la instancia y sin llaves en el `.env`), pero hoy no se usa. Los respaldos de `scripts/deploy.sh` incluyen la base de datos, no los archivos.
- **Dominio:** la demo usa `18-207-124-240.sslip.io`. sslip.io es un servicio de DNS que responde con la IP escrita en el nombre, así que no hay que registrar un dominio ni configurar DNS: basta con la IP pública de la instancia de Lightsail.

### Cómo desplegar a la demo
Servidor: Lightsail con Ubuntu en `18.207.124.240`, usuario `ubuntu`, llave `~/.ssh/dde-probee-stg.pem` (la llave no está en el repo; hay que pedirla al equipo). Se despliega siempre desde `main`, ya mergeado y subido.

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
- La fecha de verificación y los cálculos usan la fecha de corte de cada proyecto (o la de hoy, si no tiene), para que la demo se comporte igual cualquier día.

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
