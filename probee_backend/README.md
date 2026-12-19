# Probee Backend

API FastAPI con PostgreSQL (pgvector). Arquitectura Screaming: `router → service → repository → model`.

## Estructura

```
src/
├── core/          configuración, base de datos, excepciones, guards, clientes
├── modules/{mod}/ models, schemas, repositories, services, routes
├── shared/        helpers, services de APIs externas, constantes
├── main.py
└── router.py
alembic/           migraciones (versionado secuencial 001, 002, ...)
docker/            Dockerfile, entrypoint y docker-compose
scripts/           docker-up.sh
templates/         recursos estáticos (no código)
test/              integration, e2e y soporte
```

## Variables de entorno

Copia `.env.example` a `.env` y ajusta los valores. Todas son obligatorias; el archivo va sin comillas.

## Levantar con Docker

```
env -u DB_HOST ./scripts/docker-up.sh up -d --build
```

La API queda en `http://localhost:${APP_PORT}${API_PREFIX}/health`. El compose crea la red `probee-network`, que usa el frontend.

## Pruebas

```
pip install -r requirements-dev.txt
pytest
```
