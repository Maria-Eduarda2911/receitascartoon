#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "====================================================="
echo "Receitas Toon - Deploy no Kubernetes (Web + Postgres)"
echo "====================================================="

for cmd in kubectl minikube docker; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "Erro: '$cmd' não encontrado no PATH."
        exit 1
    fi
done

if ! docker info >/dev/null 2>&1; then
    echo "Erro: não foi possível acessar o daemon Docker, necessário para construir a imagem."
    exit 1
fi

MINIKUBE_HOST="$(minikube status --format='{{.Host}}' 2>/dev/null || true)"
if [[ "$MINIKUBE_HOST" != "Running" ]]; then
    echo "==> Iniciando o cluster Minikube..."
    minikube start --driver=docker --wait=all --wait-timeout=5m
else
    echo "==> Cluster Minikube já está ativo."
fi

echo "==> Verificando conexão com o cluster Kubernetes..."
if ! timeout 15s kubectl --request-timeout=5s cluster-info; then
    CONTEXT="$(kubectl config current-context 2>/dev/null || echo desconhecido)"
    echo "Erro: sem conexão com o cluster do contexto '$CONTEXT'."
    exit 1
fi

IMAGE_NAME="localhost/receitas-toon:1.0"
echo "==> Construindo a imagem da aplicação..."
docker build -f app/Dockerfile -t "$IMAGE_NAME" .
echo "==> Carregando a imagem no Minikube..."
minikube image load "$IMAGE_NAME"

echo "==> Aplicando os recursos Kubernetes..."
kubectl apply -f k8s/postgres-pvc.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/app.yaml
kubectl apply -f k8s/hpa.yaml
kubectl apply -f k8s/ingress.yaml

echo "==> Aguardando o PostgreSQL ficar pronto..."
kubectl rollout status deployment/postgres --timeout=300s

echo "==> Aguardando a aplicação web ficar pronta..."
kubectl rollout status deployment/receitas-web --timeout=300s

NODE_PORT="$(kubectl get service receitas-web -o jsonpath='{.spec.ports[0].nodePort}')"
WEB_PORT="${WEB_PORT:-8080}"

echo ""
echo "====================================================="
echo " Deploy concluído no Kubernetes."
echo " Porta NodePort atribuída: $NODE_PORT"
echo " Iniciando acesso local em http://localhost:$WEB_PORT"
echo " Pressione Ctrl+C para encerrar o port-forward."
echo "====================================================="

exec kubectl port-forward --address 0.0.0.0 "service/receitas-web" "$WEB_PORT:80"