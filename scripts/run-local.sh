#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

command -v docker >/dev/null 2>&1 || {
  echo "Erro: Docker nao encontrado no PATH" >&2
  exit 1
}

docker compose version >/dev/null 2>&1 || {
  echo "Erro: Docker Compose nao encontrado" >&2
  exit 1
}

docker compose -f docker-compose.local.yml up --build -d

echo "Aguardando a aplicacao..."
for _ in {1..30}; do
  code="$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/ || true)"
  if [[ "$code" == "200" ]]; then
    echo "Aplicacao disponivel em http://127.0.0.1:8080/"
    exit 0
  fi
  sleep 1
done

echo "Erro: aplicacao nao ficou pronta" >&2
docker compose -f docker-compose.local.yml logs
exit 1
