#!/usr/bin/env bash
# Uso:
#   scripts/configure.sh                        -> reutiliza a configuracao ou pergunta uma vez
#   scripts/configure.sh eth0 IP_API IP_APP ghcr.io/usuario
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$ROOT/scripts/.receitascartoon.env"
cd "$ROOT"

OLD_IFACE="" OLD_API_VIP="" OLD_APP_VIP="" OLD_IMAGE_PREFIX="" OLD_TOKEN=""
if [[ -r "$CONFIG" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$CONFIG"
  set +a
  OLD_IFACE="${K3S_INTERFACE:-}"
  OLD_API_VIP="${API_VIP:-}"
  OLD_APP_VIP="${APP_VIP:-}"
  OLD_IMAGE_PREFIX="${IMAGE_PREFIX:-}"
  OLD_TOKEN="${K3S_TOKEN:-}"
fi

case "$#" in
  0)
    ;;
  4)
    export K3S_INTERFACE="$1"
    export API_VIP="$2"
    export APP_VIP="$3"
    export IMAGE_PREFIX="$4"
    ;;
  *)
    echo "Uso: scripts/configure.sh [interface vip-api vip-app prefixo-das-imagens]" >&2
    exit 1
    ;;
esac

infer_iface() {
  ip route get 1.1.1.1 2>/dev/null | awk '{for (i=1;i<=NF;i++) if ($i=="dev") {print $(i+1); exit}}'
}

if [[ -z "${K3S_INTERFACE:-}" ]]; then
  read -r -p "Interface da rede (ex.: eth0) [$(infer_iface)]: " K3S_INTERFACE
  K3S_INTERFACE="${K3S_INTERFACE:-$(infer_iface)}"
fi
if [[ -z "${API_VIP:-}" ]]; then
  read -r -p "VIP da API Kubernetes: " API_VIP
fi
if [[ -z "${APP_VIP:-}" ]]; then
  read -r -p "VIP da aplicacao: " APP_VIP
fi
if [[ -z "${IMAGE_PREFIX:-}" ]]; then
  read -r -p "Prefixo das imagens (ex.: ghcr.io/usuario): " IMAGE_PREFIX
fi

[[ -n "$K3S_INTERFACE" ]] || { echo "Erro: interface nao informada" >&2; exit 1; }
[[ -n "$API_VIP" ]] || { echo "Erro: VIP da API nao informado" >&2; exit 1; }
[[ -n "$APP_VIP" ]] || { echo "Erro: VIP da aplicacao nao informado" >&2; exit 1; }
[[ -n "$IMAGE_PREFIX" ]] || { echo "Erro: prefixo das imagens nao informado" >&2; exit 1; }

K3S_TOKEN="${K3S_TOKEN:-}"
if [[ -z "$K3S_TOKEN" || "$K3S_TOKEN" == "__TOKEN__" ]]; then
  K3S_TOKEN="$(openssl rand -hex 24)"
fi
K3S_NODE="${K3S_NODE:-}"
K3S_NODE_USER="${K3S_NODE_USER:-}"

replace_configured_value() {
  local old="$1"
  local new="$2"
  if [[ -n "$old" && "$old" != "$new" ]]; then
    grep -rlF "$old" k3s manifests | xargs -r sed -i "s|$old|$new|g"
  fi
}

replace_configured_value "${OLD_IFACE:-}" "$K3S_INTERFACE"
replace_configured_value "${OLD_API_VIP:-}" "$API_VIP"
replace_configured_value "${OLD_APP_VIP:-}" "$APP_VIP"
replace_configured_value "${OLD_IMAGE_PREFIX:-}" "$IMAGE_PREFIX"
replace_configured_value "${OLD_TOKEN:-}" "$K3S_TOKEN"

sed -i \
  -e "s|__IFACE__|$K3S_INTERFACE|g" \
  -e "s|__API_VIP__|$API_VIP|g" \
  -e "s|__APP_VIP__|$APP_VIP|g" \
  -e "s|__IMAGE_PREFIX__|$IMAGE_PREFIX|g" \
  -e "s|__TOKEN__|$K3S_TOKEN|g" \
  k3s/kube-vip.yaml k3s/config-node*.yaml manifests/*.yaml

umask 077
cat > "$CONFIG" <<EOF
K3S_INTERFACE=$(printf '%q' "$K3S_INTERFACE")
API_VIP=$(printf '%q' "$API_VIP")
APP_VIP=$(printf '%q' "$APP_VIP")
IMAGE_PREFIX=$(printf '%q' "$IMAGE_PREFIX")
K3S_TOKEN=$(printf '%q' "$K3S_TOKEN")
K3S_NODE=$(printf '%q' "$K3S_NODE")
K3S_NODE_USER=$(printf '%q' "$K3S_NODE_USER")
EOF
chmod 600 "$CONFIG"

touch "$ROOT/.gitignore"
grep -qxF 'scripts/.receitascartoon.env' "$ROOT/.gitignore" ||
  printf 'scripts/.receitascartoon.env\n' >> "$ROOT/.gitignore"

echo "Configuracao salva em scripts/.receitascartoon.env"
echo "Placeholders restantes:"
grep -rnE '__[A-Z_]+__' k3s manifests 2>/dev/null || echo "nenhum"
