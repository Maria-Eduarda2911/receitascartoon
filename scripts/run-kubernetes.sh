#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

command -v minikube >/dev/null 2>&1 || { echo "Erro: minikube nao encontrado" >&2; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "Erro: kubectl nao encontrado" >&2; exit 1; }

docker compose -f docker-compose.local.yml down >/dev/null 2>&1 || true

minikube start --driver=docker --nodes=1 --cpus=2 --memory=6144
docker build -f app/Dockerfile -t receitascartoon-backend:local .
docker build -f frontend/Dockerfile -t receitascartoon-frontend:local .
minikube image load receitascartoon-backend:local
minikube image load receitascartoon-frontend:local

kubectl apply -f k8s-local/00-namespace.yaml
kubectl apply -f k8s-local/20-backend.yaml
kubectl apply -f k8s-local/30-frontend.yaml

kubectl -n receitas rollout status deployment/receitas-backend --timeout=5m
kubectl -n receitas rollout status deployment/receitas-frontend --timeout=5m

echo
kubectl get nodes -o wide
kubectl -n receitas get pods -o wide
kubectl -n receitas get services

URL="$(minikube service receitas-frontend -n receitas --url)"
echo "Aplicacao no Kubernetes: $URL"
