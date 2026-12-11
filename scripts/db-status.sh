#!/usr/bin/env bash
# Mostra o papel de cada instância do PostgreSQL e quantas receitas cada uma enxerga.
NS=receitas
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$ROOT/scripts/.receitascartoon.env"
if [[ -r "$CONFIG" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$CONFIG"
  set +a
fi
if [[ -z "${KUBECONFIG:-}" && -r "/etc/rancher/k3s/k3s.yaml" ]]; then
  export KUBECONFIG="/etc/rancher/k3s/k3s.yaml"
fi
if [[ -r "$HOME/.kube/config" && -n "${API_VIP:-}" ]]; then
  sed -i "s|127\\.0\\.0\\.1|$API_VIP|g" "$HOME/.kube/config"
fi
kubectl config current-context >/dev/null 2>&1 ||
  { echo "Erro: configure o kubeconfig antes de consultar o banco" >&2; exit 1; }
kubectl -n $NS get cluster receitas-db
echo
for p in $(kubectl -n $NS get pod -l cnpg.io/cluster=receitas-db,cnpg.io/instanceRole -o name 2>/dev/null); do
  role=$(kubectl -n $NS get "$p" -o jsonpath='{.metadata.labels.cnpg\.io/instanceRole}')
  node=$(kubectl -n $NS get "$p" -o jsonpath='{.spec.nodeName}')
  n=$(kubectl -n $NS exec "$p" -c postgres -- psql -U postgres -d receitas -Atc 'SELECT count(*) FROM receitas' 2>/dev/null || echo "?")
  printf '%-16s %-8s %-10s receitas=%s\n' "${p#pod/}" "$role" "$node" "$n"
done
