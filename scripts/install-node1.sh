#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$ROOT/scripts/.receitascartoon.env"
[[ -r "$CONFIG" ]] || { echo "Erro: execute scripts/configure.sh primeiro" >&2; exit 1; }
set -a
# shellcheck disable=SC1090
source "$CONFIG"
set +a

grep -qE '__[A-Z_]+__' "$ROOT/k3s/config-node1.yaml" "$ROOT/k3s/kube-vip.yaml" &&
  { echo "Erro: execute scripts/configure.sh novamente" >&2; exit 1; }

sudo -A mkdir -p /etc/rancher/k3s /var/lib/rancher/k3s/server/manifests
sudo -A cp "$ROOT/k3s/config-node1.yaml" /etc/rancher/k3s/config.yaml
sudo -A cp "$ROOT/k3s/kube-vip.yaml" /var/lib/rancher/k3s/server/manifests/kube-vip.yaml
curl -sfL https://get.k3s.io | sudo -A sh -s - server

echo "Aguardando o k3s ficar pronto..."
sudo -A k3s kubectl wait --for=condition=Ready node --all --timeout=5m
sudo -A k3s kubectl get nodes -o wide
