#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

WEB_PORT="${WEB_PORT:-8080}"
IMAGE_NAME="localhost/receitas-toon:1.0"
MINIKUBE_PROFILE="${MINIKUBE_PROFILE:-minikube}"
KUBECTL=(kubectl --context="$MINIKUBE_PROFILE")

echo "====================================================="
echo "Receitas Toon - Deploy Kubernetes (Linux/Win/Codespace)"
echo "====================================================="

# Aviso amigável caso alguém execute diretamente no Git Bash do Windows fora do WSL2
if [[ "${MSYSTEM:-}" == MINGW* || "${MSYSTEM:-}" == MSYS* ]]; then
    echo "Aviso: detectado ambiente Git Bash no Windows."
    echo "Para melhor compatibilidade com minikube e kubectl, execute este script dentro do WSL2 (Ubuntu)."
fi

for cmd in kubectl minikube; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "Erro: '$cmd' não encontrado no PATH." >&2
        echo "Instale kubectl e minikube antes de continuar." >&2
        exit 1
    fi
done

CONTAINER_ENGINE=""
for engine in podman docker; do
    if command -v "$engine" >/dev/null 2>&1 && "$engine" info >/dev/null 2>&1; then
        CONTAINER_ENGINE="$engine"
        break
    fi
done

if [[ -z "$CONTAINER_ENGINE" ]]; then
    echo "Erro: nenhum engine de container ativo (podman ou docker) foi encontrado." >&2
    echo "Inicie o Podman/Docker Desktop ou o serviço do engine e tente novamente." >&2
    exit 1
fi

echo "==> Engine de container detectado: $CONTAINER_ENGINE"

MINIKUBE_ARGS=(-p "$MINIKUBE_PROFILE" --wait=all --wait-timeout=5m)

# Em Codespaces ou execução como root, força o driver docker quando necessário
IS_ROOT=0
if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    IS_ROOT=1
fi

if [[ "$CONTAINER_ENGINE" == "docker" && ( "$IS_ROOT" -eq 1 || -n "${CODESPACES:-}" ) ]]; then
    MINIKUBE_ARGS+=(--driver=docker --force)
elif [[ "$CONTAINER_ENGINE" == "podman" && "$IS_ROOT" -eq 1 ]]; then
    MINIKUBE_ARGS+=(--driver=podman --force)
fi

MINIKUBE_STATUS="$(minikube status -p "$MINIKUBE_PROFILE" --format='{{.Host}} {{.Kubelet}} {{.APIServer}}' 2>/dev/null || true)"
if [[ "$MINIKUBE_STATUS" != "Running Running Running" ]]; then
    echo "==> Iniciando cluster Minikube ($MINIKUBE_PROFILE)..."
    minikube start "${MINIKUBE_ARGS[@]}"
else
    echo "==> Cluster Minikube ($MINIKUBE_PROFILE) já está em execução."
fi

minikube update-context -p "$MINIKUBE_PROFILE"

echo "==> Verificando conexão com o cluster Kubernetes..."
if ! "${KUBECTL[@]}" --request-timeout=15s cluster-info >/dev/null; then
    echo "Erro: o kubectl não conseguiu conectar ao cluster '$MINIKUBE_PROFILE'." >&2
    exit 1
fi

echo "==> Construindo a imagem ($IMAGE_NAME)..."
"$CONTAINER_ENGINE" build -f app/Dockerfile -t "$IMAGE_NAME" .

echo "==> Carregando a imagem no Minikube..."
if [[ "$CONTAINER_ENGINE" == "podman" ]]; then
    TAR_FILE="$(mktemp /tmp/receitas-toon-XXXXXX.tar)"
    trap 'rm -f "$TAR_FILE"' EXIT
    podman save -o "$TAR_FILE" "$IMAGE_NAME"
    minikube image load -p "$MINIKUBE_PROFILE" "$TAR_FILE"
else
    minikube image load -p "$MINIKUBE_PROFILE" "$IMAGE_NAME"
fi

echo "==> Aplicando manifestos Kubernetes..."
"${KUBECTL[@]}" apply -f k8s/postgres-pvc.yaml
"${KUBECTL[@]}" apply -f k8s/secret.yaml
"${KUBECTL[@]}" apply -f k8s/postgres.yaml
"${KUBECTL[@]}" apply -f k8s/app.yaml
"${KUBECTL[@]}" apply -f k8s/hpa.yaml
"${KUBECTL[@]}" apply -f k8s/ingress.yaml

echo "==> Aguardando PostgreSQL ficar pronto..."
"${KUBECTL[@]}" rollout status deployment/postgres --timeout=300s

echo "==> Aguardando aplicação web ficar pronta..."
"${KUBECTL[@]}" rollout status deployment/receitas-web --timeout=300s

echo ""
echo "====================================================="
echo " Deploy concluído no Kubernetes!"
echo " Acesse em: http://localhost:$WEB_PORT"
echo " Encerre com Ctrl+C quando terminar."
echo "====================================================="

exec "${KUBECTL[@]}" port-forward --address 0.0.0.0 "service/receitas-web" "$WEB_PORT:80"