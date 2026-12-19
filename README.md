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
| `probee_frontend/` | Next.js 15, React 19, Tailwind y TypeScript estricto. Plano 2D y 3D, panel, kanban y roles. |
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

Con los valores de ejemplo, la API queda en `http://localhost:8010/api/v1/health` y la interfaz en `http://localhost:3010`.

### Pruebas

- Frontend: `cd probee_frontend && pnpm install && pnpm test`.
- Backend: `cd probee_backend && pip install -r requirements-dev.txt && pytest`.

### Flujo de trabajo

Una rama por desarrollo (`feature/<desarrollo>`) que sale de `main` y vuelve por pull request. Los commits siguen Conventional Commits.
