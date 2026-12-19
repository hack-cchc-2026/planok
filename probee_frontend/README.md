# Probee Frontend

Next.js 15 (App Router), React 19, Tailwind 3 y TypeScript estricto, con pnpm.

## Estructura

```
src/
├── app/          rutas y route handlers
├── core/         infraestructura (layout, stores globales)
├── modules/{mod}/ components, hooks, stores, lib
├── shared/       lib (api, constants, format) y ui (design system)
└── types/        tipos compartidos
docker/           Dockerfile y docker-compose
scripts/          docker-up.sh
```

Los módulos no se importan entre sí; lo común vive en `shared/`.

## Variables de entorno

Copia `.env.example` a `.env`. El archivo va sin comillas.

## Levantar con Docker

El backend debe estar levantado primero (crea la red `probee-network`).

```
./scripts/docker-up.sh up -d --build
```

Disponible en `http://localhost:${FRONTEND_PORT}`.

## Desarrollo local

```
pnpm install
pnpm dev
pnpm test
```
