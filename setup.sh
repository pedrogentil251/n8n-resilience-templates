#!/usr/bin/env bash
set -euo pipefail
pkill -f chaos_api.py >/dev/null 2>&1 || true
pkill -f 'n8n start' >/dev/null 2>&1 || true
export DB_TYPE=postgresdb
export DB_POSTGRESDB_HOST=127.0.0.1
export DB_POSTGRESDB_PORT=5432
export DB_POSTGRESDB_DATABASE=n8n_core
export DB_POSTGRESDB_USER=${DB_USER:-n8n_operator}
export DB_POSTGRESDB_PASSWORD=${DB_PASSWORD:?defina DB_PASSWORD}
export N8N_HOST=127.0.0.1
export N8N_PORT=5678
export N8N_PROTOCOL=http
export WEBHOOK_URL=http://127.0.0.1:5678/
export N8N_SECURE_COOKIE=false
export EXECUTIONS_DATA_PRUNE=true
export EXECUTIONS_DATA_MAX_AGE=72
nohup python3 infra/chaos_api.py > chaos_api.log 2>&1 &
nohup n8n start > n8n.log 2>&1 &
echo "Servicos iniciados: n8n (5678 -> Postgres n8n_core) | Chaos API (8001)"
