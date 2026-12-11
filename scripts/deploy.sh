#!/usr/bin/env bash
# Uso:
#   scripts/deploy.sh            -> menu com 4 opcao
#   scripts/deploy.sh all        -> banco, backend e frontend
#   scripts/deploy.sh banco      -> operador CloudNativePG e banco
#   scripts/deploy.sh back       -> backend
#   scripts/deploy.sh front      -> frontend
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

NAMESPACE="receitas"
OPERATOR_NAMESPACE="cnpg-system"

die() {
  echo "Erro: $*" >&2
  exit 1
}

check_kubectl() {
  command -v kubectl >/dev/null 2>&1 || die "kubectl nao encontrado no PATH"
  kubectl cluster-info >/dev/null 2>&1 || die "kubectl nao conseguiu acessar o cluster"
}

ensure_namespace() {
  kubectl apply -f manifests/00-namespace.yaml
}

deploy_database() {
  command -v helm >/dev/null 2>&1 || die "helm nao encontrado no PATH"

  ensure_namespace

  echo "==> Instalando/atualizando o operador CloudNativePG..."
  helm repo add cnpg https://cloudnative-pg.github.io/charts >/dev/null 2>&1 || true
  helm repo update cnpg
  helm upgrade --install cnpg cnpg/cloudnative-pg \
    --namespace "$OPERATOR_NAMESPACE" \
    --create-namespace \
    --wait \
    --timeout 5m \
    -f k3s/cnpg-values.yaml

  kubectl -n "$OPERATOR_NAMESPACE" rollout status \
    deployment/cnpg-cloudnative-pg --timeout=5m

  echo "==> Criando o PostgreSQL replicado..."
  kubectl apply -f manifests/10-postgres-cluster.yaml
  kubectl -n "$NAMESPACE" wait \
    --for=condition=Ready cluster/receitas-db --timeout=10m
  kubectl -n "$NAMESPACE" get cluster receitas-db
  kubectl -n "$NAMESPACE" get pods -l cnpg.io/cluster=receitas-db -o wide
}

deploy_backend() {
  ensure_namespace

  echo "==> Subindo o backend..."
  kubectl apply -f manifests/20-backend.yaml
  kubectl -n "$NAMESPACE" rollout status \
    deployment/receitas-backend --timeout=5m
  kubectl -n "$NAMESPACE" get pods -l app=receitas-backend -o wide
}

deploy_frontend() {
  ensure_namespace

  echo "==> Subindo o frontend..."
  kubectl apply -f manifests/30-frontend.yaml
  kubectl -n "$NAMESPACE" rollout status \
    deployment/receitas-frontend --timeout=5m
  kubectl -n "$NAMESPACE" get service receitas-frontend
  kubectl -n "$NAMESPACE" get pods -l app=receitas-frontend -o wide
}

deploy_all() {
  deploy_database
  deploy_backend
  deploy_frontend

  echo "==> Ajustando o CoreDNS para alta disponibilidade..."
  kubectl -n kube-system scale deployment coredns --replicas=3

  echo
  echo "Projeto implantado."
  kubectl get nodes -o wide
  kubectl -n "$NAMESPACE" get pods -o wide
  kubectl -n "$NAMESPACE" get services
}

show_menu() {
  echo "Projeto Receitas Toon - Kubernetes"
  echo
  echo "1) Subir todos (banco + backend + frontend)"
  echo "2) Subir especifico: banco"
  echo "3) Subir especifico: back"
  echo "4) Subir especifico: front"
  echo "5) Sair"
  echo
  read -r -p "Escolha uma opcao [1-5]: " option

  case "$option" in
    1) deploy_all ;;
    2) deploy_database ;;
    3) deploy_backend ;;
    4) deploy_frontend ;;
    5) exit 0 ;;
    *) die "opcao invalida: $option" ;;
  esac
}

check_kubectl

case "${1:-}" in
  "")
    show_menu
    ;;
  all|todos|tudo)
    deploy_all
    ;;
  banco|db|database)
    deploy_database
    ;;
  back|backend)
    deploy_backend
    ;;
  front|frontend)
    deploy_frontend
    ;;
  *)
    echo "Uso: scripts/deploy.sh [all|banco|back|front]"
    exit 1
    ;;
esac
