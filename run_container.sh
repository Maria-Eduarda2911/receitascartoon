#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "====================================================="
echo "Receitas Toon - Subindo via Container (Podman/Docker)"
echo "====================================================="

# Para e remove container anterior se existir
if podman ps -a --format "{{.Names}}" | grep -q "receitascartoon_web_1"; then
    echo "Removendo container anterior (receitascartoon_web_1)..."
    podman stop receitascartoon_web_1 2>/dev/null || true
    podman rm receitascartoon_web_1 2>/dev/null || true
fi

echo "==> Construindo imagem a partir da raiz do projeto..."
podman build -f app/Dockerfile -t receitascartoon_web:latest .

echo "==> Iniciando container web na porta 8080..."
podman run -d \
    --name receitascartoon_web_1 \
    -p 8080:5000 \
    -e USE_SQLITE=1 \
    receitascartoon_web:latest

echo ""
echo "====================================================="
echo " Sucesso! Aplicação rodando em container."
echo " Acesse no navegador: http://localhost:8080"
echo "====================================================="
