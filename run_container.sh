#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "====================================================="
echo "Receitas Toon - Deploy no Kubernetes (Web + Postgres)"
echo "====================================================="

if ! command -v kubectl >/dev/null 2>&1; then
    echo "Erro: kubectl não encontrado no PATH."
    exit 1
fi

kubectl cluster-info >/dev/null 2>&1 || {
    echo "Erro: não foi possível conectar a um cluster Kubernetes ativo."
    exit 1
}

echo "Aviso: a imagem localhost/receitas-toon:1.0 deve estar carregada nos nós do cluster."
echo "==> Aplicando os recursos Kubernetes..."
kubectl apply -f k8s/postgres-pvc.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/app.yaml
kubectl apply -f k8s/hpa.yaml
kubectl apply -f k8s/ingress.yaml

echo "==> Aguardando o PostgreSQL ficar pronto..."
kubectl rollout status deployment/postgres --timeout=180s

echo "==> Aguardando a aplicação web ficar pronta..."
kubectl rollout status deployment/receitas-web --timeout=180s

echo ""
echo "====================================================="
echo " Sucesso! Web e PostgreSQL rodando no Kubernetes."
echo " Acesse com: kubectl port-forward svc/receitas-web 8080:80"
echo "   Acesse: http://localhost:8080"
echo "====================================================="