#!/usr/bin/env bash
# Despliega el commit actual (HEAD) en el servidor de staging/demo.
# Uso: scripts/deploy.sh            (usa los valores por defecto de abajo)
#      DEPLOY_PEM=/ruta/llave.pem scripts/deploy.sh
set -euo pipefail

DEPLOY_HOST="${DEPLOY_HOST:-ubuntu@18.207.124.240}"
DEPLOY_PEM="${DEPLOY_PEM:-$HOME/.ssh/dde-probee-stg.pem}"
REMOTE_DIR="${REMOTE_DIR:-probee}"
SSH_CMD=(ssh -i "$DEPLOY_PEM" -o BatchMode=yes -o StrictHostKeyChecking=accept-new)

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

[ -f "$DEPLOY_PEM" ] || { echo "No existe la llave $DEPLOY_PEM. Indica la ruta con DEPLOY_PEM=..." >&2; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "Hay cambios sin commit: se despliega solo lo commiteado (HEAD)." >&2; }
echo "Desplegando $(git rev-parse --short HEAD) ($(git branch --show-current)) en $DEPLOY_HOST"

# 1. Respaldo de variables y base de datos antes de tocar nada.
"${SSH_CMD[@]}" "$DEPLOY_HOST" bash -s <<REMOTE
set -euo pipefail
backup=~/backups/\$(date +%Y%m%d-%H%M%S)
mkdir -p "\$backup" && chmod 700 "\$backup"
cp ~/$REMOTE_DIR/probee_backend/.env "\$backup/backend.env"
cp ~/$REMOTE_DIR/probee_frontend/.env "\$backup/frontend.env"
cp ~/$REMOTE_DIR/probee_backoffice/.env "\$backup/backoffice.env"
env_value() { grep -E "^\$1=" ~/$REMOTE_DIR/probee_backend/.env | head -1 | cut -d= -f2-; }
docker exec probee-postgres pg_dump -U "\$(env_value DB_USER)" -Fc "\$(env_value DB_NAME)" > "\$backup/db.dump"
echo "Respaldo en \$backup"
REMOTE

# 2. Copia el código exportado de git (sin .env, storage ni logs del servidor).
export_dir="$(mktemp -d)"
trap 'rm -rf "$export_dir"' EXIT
git archive HEAD | tar -x -C "$export_dir"
rsync -az --delete -e "ssh -i $DEPLOY_PEM -o BatchMode=yes" \
  --exclude '.env' --exclude 'storage/' --exclude 'logs/' \
  "$export_dir"/ "$DEPLOY_HOST:$REMOTE_DIR/"

# 3. Reconstruye y levanta los servicios. El backend aplica las migraciones al arrancar (entrypoint.sh).
"${SSH_CMD[@]}" "$DEPLOY_HOST" bash -s <<REMOTE
set -euo pipefail
cd ~/$REMOTE_DIR
for app in probee_backend probee_frontend probee_backoffice; do
  (cd \$app && docker compose --env-file .env -f docker/docker-compose.yml up -d --build)
done
docker image prune -f >/dev/null
REMOTE

# 4. Verifica.
"${SSH_CMD[@]}" "$DEPLOY_HOST" 'for i in $(seq 1 30); do
  bad=$(docker ps --format "{{.Names}} {{.Status}}" | grep -v "healthy\|probee-caddy" || true)
  [ -z "$bad" ] && break; sleep 4; done
docker ps --format "table {{.Names}}\t{{.Status}}"
[ -z "$bad" ] || { echo "Servicios no sanos:"; echo "$bad"; exit 1; }'
echo "Listo: https://18-207-124-240.sslip.io"
