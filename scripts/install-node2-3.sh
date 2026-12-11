#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$ROOT/scripts/.receitascartoon.env"
[[ -r "$CONFIG" ]] || { echo "Erro: execute scripts/configure.sh primeiro" >&2; exit 1; }
set -a
# shellcheck disable=SC1090
source "$CONFIG"
set +a

grep -qE '__[A-Z_]+__' "$ROOT/k3s/config-node2-3.yaml" &&
  { echo "Erro: execute scripts/configure.sh novamente" >&2; exit 1; }

sudo -A mkdir -p /etc/rancher/k3s
sudo -A cp "$ROOT/k3s/config-node2-3.yaml" /etc/rancher/k3s/config.yaml
curl -sfL https://get.k3s.io | sudo -A sh -s - server

echo "Instalacao enviada. Aguarde a entrada no cluster pelo VIP da API."
