#!/usr/bin/env bash
# Uso: scripts/monitor.sh [VIP]  -> 200 = no ar, 000 = sem resposta
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$ROOT/scripts/.receitascartoon.env"
if [[ -r "$CONFIG" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$CONFIG"
  set +a
fi
VIP="${1:-${APP_VIP:-}}"
[[ -n "$VIP" ]] || { echo "Erro: execute scripts/configure.sh antes ou informe o VIP" >&2; exit 1; }
while true; do
  printf '%s ' "$(date +%T)"
  curl -s -o /dev/null -m 2 -w '%{http_code}\n' "http://$VIP/"
  sleep 1
done
