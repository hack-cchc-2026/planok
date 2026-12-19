# Probee Backoffice

Backoffice de plataforma. Gestiona organizaciones (tenencias identificadas por slug), los módulos habilitados en cada una, sus usuarios con permisos por módulo (RBAC) y los administradores de plataforma. Next.js 15, React 19, Tailwind 3 y TypeScript estricto, con pnpm.

Los administradores de plataforma son una entidad distinta de los usuarios de organización. Tienen su propio inicio de sesión (`POST /api/v1/platform/auth/login`) y su token no sirve en la app de las organizaciones, ni al revés.

## Estructura

```
src/
├── app/           rutas y route handler (proxy solo hacia /api/v1/platform/*)
├── core/          sesión y layout
├── modules/{mod}/ tenants, admins
└── shared/        lib (api, catálogo de módulos) y ui
```

## Variables de entorno

Copia `.env.example` a `.env`. El archivo va sin comillas.

## Levantar con Docker

El backend debe estar levantado primero (crea la red `probee-network`). El puerto se publica solo en `127.0.0.1`; en la EC2 se entra por túnel SSH.

```
./scripts/docker-up.sh up -d --build
```

Disponible en `http://localhost:${BACKOFFICE_PORT}`. El primer administrador se crea al arrancar el backend con `PLATFORM_ADMIN_EMAIL` y `PLATFORM_ADMIN_PASSWORD`.

## Desarrollo local

```
pnpm install
pnpm dev
pnpm test
```
