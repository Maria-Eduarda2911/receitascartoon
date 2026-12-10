#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "====================================================="
echo "Receitas Toon - Deploy no Kubernetes (Web + Postgres)"
echo "====================================================="

for cmd in kubectl minikube podman; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "Erro: '$cmd' não encontrado no PATH."
        exit 1
    fi
done

if ! podman info >/dev/null 2>&1; then
    echo "Erro: não foi possível acessar o Podman, necessário para construir a imagem."
    exit 1
fi

MINIKUBE_STATUS="$(minikube status --format='{{.Host}} {{.Kubelet}} {{.APIServer}}' 2>/dev/null || true)"
if [[ "$MINIKUBE_STATUS" != "Running Running Running" ]]; then
    echo "==> Iniciando o cluster Minikube..."
    minikube start --driver=podman --wait=all --wait-timeout=5m
else
    echo "==> Cluster Minikube já está ativo."
fi

minikube update-context
KUBECTL=(kubectl --context=minikube)

echo "==> Verificando conexão com o cluster Kubernetes..."
if ! timeout 15s "${KUBECTL[@]}" --request-timeout=5s cluster-info; then
    echo "Erro: sem conexão com o cluster Minikube (contexto 'minikube')."
    exit 1
fi

IMAGE_NAME="localhost/receitas-toon:1.0"
echo "==> Construindo a imagem da aplicação..."
podman build -f app/Dockerfile -t "$IMAGE_NAME" .
echo "==> Carregando a imagem no Minikube..."
minikube image load "$IMAGE_NAME"

echo "==> Aplicando os recursos Kubernetes..."
"${KUBECTL[@]}" apply -f k8s/postgres-pvc.yaml
"${KUBECTL[@]}" apply -f k8s/secret.yaml
"${KUBECTL[@]}" apply -f k8s/postgres.yaml
"${KUBECTL[@]}" apply -f k8s/app.yaml
"${KUBECTL[@]}" apply -f k8s/hpa.yaml
"${KUBECTL[@]}" apply -f k8s/ingress.yaml

echo "==> Aguardando o PostgreSQL ficar pronto..."
"${KUBECTL[@]}" rollout status deployment/postgres --timeout=300s

echo "==> Aguardando a aplicação web ficar pronta..."
"${KUBECTL[@]}" rollout status deployment/receitas-web --timeout=300s

NODE_PORT="$("${KUBECTL[@]}" get service receitas-web -o jsonpath='{.spec.ports[0].nodePort}')"
WEB_PORT="${WEB_PORT:-8080}"

echo ""
echo "====================================================="
echo " Deploy concluído no Kubernetes."
echo " Porta NodePort atribuída: $NODE_PORT"
echo " Iniciando acesso local em http://localhost:$WEB_PORT"
echo " Pressione Ctrl+C para encerrar o port-forward."
echo "====================================================="

exec "${KUBECTL[@]}" port-forward --address 0.0.0.0 "service/receitas-web" "$WEB_PORT:80"
