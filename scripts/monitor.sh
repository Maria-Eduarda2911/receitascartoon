#!/usr/bin/env bash
# Uso: scripts/monitor.sh <VIP>   -> 200 = no ar, 000 = sem resposta
VIP="${1:?informe o vIP}"
while true; do
  printf '%s ' "$(date +%T)"
  curl -s -o /dev/null -m 2 -w '%{http_code}\n' "http://$VIP/"
  sleep 1
done
