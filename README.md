# PlanOK

Repositorio del equipo **PlanOK** en el Hack 2026 CChC (18 al 20 de diciembre de 2026).

**Track:** Agentes para la cadena de valor

## Probee

Verifica el avance de una obra con fotos geolocalizadas, mide la desviación contra la planificación y deja la decisión final en una persona. Las reglas y los cálculos son código determinista: ningún modelo decide un resultado. El caso de prueba es un auditorio tratado como obra en construcción.

La especificación y las decisiones acordadas están en [`docs/probee-mvp.md`](docs/probee-mvp.md).

### Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `probee_backend/` | API FastAPI, PostgreSQL (pgvector), migraciones con Alembic y reglas de negocio en Python puro. |
| `probee_frontend/` | App de cada organización (Next.js 15). Plano 2D y 3D, panel, kanban, asistente, agentes MCP y actividad. |
| `probee_backoffice/` | Backoffice de plataforma (Next.js 15): organizaciones, módulos, usuarios con permisos, asistente, MCP y actividad. |
| `docs/` | Documentos de trabajo del desarrollo. |

### Cómo levantarlo en local

Cada carpeta tiene su propio `.env.example`. Cópialo a `.env` y ajusta los valores antes de levantar.

1. Backend (crea la red `probee-network`):

   ```bash
   cd probee_backend
   cp .env.example .env
   env -u DB_HOST ./scripts/docker-up.sh up -d --build
   ```

2. Frontend (requiere que el backend esté levantado):

   ```bash
   cd probee_frontend
   cp .env.example .env
   ./scripts/docker-up.sh up -d --build
   ```

3. Backoffice de plataforma (requiere el backend):
   ```bash
   cd probee_backoffice
   cp .env.example .env
   ./scripts/docker-up.sh up -d --build
   ```

Con los valores de ejemplo, la API queda en `http://localhost:8010/api/v1/health`, la app en `http://localhost:3010` y el backoffice en `http://localhost:3020` (solo en `127.0.0.1`).

### Accesos de la demo

- Backoffice: `PLATFORM_ADMIN_EMAIL` y `PLATFORM_ADMIN_PASSWORD` del `.env` del backend.
- App: organización `demo`, usuarios `admin@`, `auditor@`, `revisor@` y `mandante@demo.probee.cl`, con la contraseña `DEMO_USER_PASSWORD`.

### Asistente y MCP

- Cada organización elige en el backoffice el modelo del asistente: el predeterminado de la plataforma, Amazon Bedrock (rol de IAM o clave de API de Bedrock), Anthropic, OpenAI o compatible, o Gemini con su clave. Las claves se guardan cifradas con una llave derivada de `JWT_SECRET`, así que si cambias ese secreto debes volver a cargar las claves.
- El predeterminado de la plataforma usa Amazon Bedrock (Converse) con el rol de IAM de la EC2. El rol necesita `bedrock:InvokeModel` sobre el perfil de inferencia de `BEDROCK_MODEL_ID` y el modelo habilitado en la región. Con `ASSISTANT_PROVIDER=disabled` el asistente responde que no está configurado.
- Cada organización tiene su servidor MCP en `<PUBLIC_BASE_URL>/mcp/<slug>`. Los agentes se conectan con OAuth 2.1 (registro dinámico, PKCE) y la cuenta de cada persona: no hay claves ni tokens que copiar. Las instrucciones por agente están en la app, en «Agentes MCP».
- `PUBLIC_BASE_URL` debe ser la URL pública del frontend (en producción, HTTPS). El frontend reenvía `/mcp`, `/oauth` y `/.well-known` al backend.
- Todo lo que hace cada persona (web, asistente y MCP) queda en su registro de actividad, visible en la app y en el backoffice.

### Pruebas

- Frontend: `cd probee_frontend && pnpm install && pnpm test`.
- Backend: `cd probee_backend && pip install -r requirements-dev.txt && pytest`.

### Flujo de trabajo

Una rama por desarrollo (`feature/<desarrollo>`) que sale de `main` y vuelve por pull request. Los commits siguen Conventional Commits.
