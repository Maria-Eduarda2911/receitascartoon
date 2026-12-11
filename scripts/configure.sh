#!/usr/bin/env bash
# Uso: scripts/configure.sh <interface> <vip-api> <vip-app> <prefixo-das-imagens>
# Ex.:  scripts/configure.sh eth0 192.168.0.240 192.168.0.241 ghcr.io/meuusuario
set -euo pipefail
[ $# -eq 4 ] || { sed -n '2,3p' "$0"; exit 1; }
cd "$(dirname "$0")/.."
sed -i "s|__IFACE__|$1|g; s|__API_VIP__|$2|g" k3s/kube-vip.yaml k3s/config-node*.yaml
sed -i "s|__APP_VIP__|$3|g; s|__IMAGE_PREFIX__|$4|g" manifests/*.yaml
echo "OK. Placeholders restantes (esperado: só __TOKEN__):"
grep -rn '__[A-Z_]*__' k3s manifests || true
