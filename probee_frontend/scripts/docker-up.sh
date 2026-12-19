#!/usr/bin/env bash
# Levanta los servicios de docker cargando el .env de la raíz del proyecto
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

docker compose --env-file "$PROJECT_ROOT/.env" -f "$PROJECT_ROOT/docker/docker-compose.yml" "$@"
