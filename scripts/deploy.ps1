param(
    [ValidateSet("all", "todos", "banco", "db", "back", "backend", "front", "frontend")]
    [string]$Component
)

$ErrorActionPreference = "Stop"
$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $Root

$Namespace = "receitas"
$OperatorNamespace = "cnpg-system"

function Test-Kubectl {
    if (-not (Get-Command kubectl -ErrorAction SilentlyContinue)) {
        throw "kubectl nao encontrado no PATH."
    }

    kubectl cluster-info *> $null
    if ($LASTEXITCODE -ne 0) {
        throw "kubectl nao conseguiu acessar o cluster."
    }
}

function Ensure-Namespace {
    kubectl apply -f "manifests/00-namespace.yaml"
    if ($LASTEXITCODE -ne 0) { throw "Falha ao criar o namespace." }
}

function Deploy-Database {
    if (-not (Get-Command helm -ErrorAction SilentlyContinue)) {
        throw "helm nao encontrado no PATH."
    }

    Ensure-Namespace

    Write-Host "==> Instalando/atualizando o operador CloudNativePG..."
    helm repo add cnpg https://cloudnative-pg.github.io/charts 2>$null
    if ($LASTEXITCODE -ne 0) { helm repo update cnpg }
    else { helm repo update cnpg }
    if ($LASTEXITCODE -ne 0) { throw "Falha ao atualizar o repositorio Helm." }

    helm upgrade --install cnpg cnpg/cloudnative-pg `
        --namespace $OperatorNamespace `
        --create-namespace `
        --wait `
        --timeout 5m `
        -f "k3s/cnpg-values.yaml"
    if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar o operador CloudNativePG." }

    kubectl -n $OperatorNamespace rollout status `
        deployment/cnpg-cloudnative-pg --timeout=5m
    if ($LASTEXITCODE -ne 0) { throw "Falha ao iniciar o operador CloudNativePG." }

    Write-Host "==> Criando o PostgreSQL replicado..."
    kubectl apply -f "manifests/10-postgres-cluster.yaml"
    if ($LASTEXITCODE -ne 0) { throw "Falha ao aplicar o cluster PostgreSQL." }

    kubectl -n $Namespace wait `
        --for=condition=Ready cluster/receitas-db --timeout=10m
    if ($LASTEXITCODE -ne 0) { throw "Timeout esperando o PostgreSQL ficar Ready." }

    kubectl -n $Namespace get cluster receitas-db
    kubectl -n $Namespace get pods -l "cnpg.io/cluster=receitas-db" -o wide
}

function Deploy-Backend {
    Ensure-Namespace
    Write-Host "==> Subindo o backend..."

    kubectl apply -f "manifests/20-backend.yaml"
    if ($LASTEXITCODE -ne 0) { throw "Falha ao aplicar o backend." }

    kubectl -n $Namespace rollout status `
        deployment/receitas-backend --timeout=5m
    if ($LASTEXITCODE -ne 0) { throw "Falha no rollout do backend." }

    kubectl -n $Namespace get pods -l "app=receitas-backend" -o wide
}

function Deploy-Frontend {
    Ensure-Namespace
    Write-Host "==> Subindo o frontend..."

    kubectl apply -f "manifests/30-frontend.yaml"
    if ($LASTEXITCODE -ne 0) { throw "Falha ao aplicar o frontend." }

    kubectl -n $Namespace rollout status `
        deployment/receitas-frontend --timeout=5m
    if ($LASTEXITCODE -ne 0) { throw "Falha no rollout do frontend." }

    kubectl -n $Namespace get service receitas-frontend
    kubectl -n $Namespace get pods -l "app=receitas-frontend" -o wide
}

function Deploy-All {
    Deploy-Database
    Deploy-Backend
    Deploy-Frontend

    Write-Host "==> Ajustando o CoreDNS para alta disponibilidade..."
    kubectl -n kube-system scale deployment coredns --replicas=3

    Write-Host ""
    Write-Host "Projeto implantado."
    kubectl get nodes -o wide
    kubectl -n $Namespace get pods -o wide
    kubectl -n $Namespace get services
}

function Show-Menu {
    Write-Host "Projeto Receitas Toon - Kubernetes"
    Write-Host ""
    Write-Host "1) Subir todos (banco + backend + frontend)"
    Write-Host "2) Subir especifico: banco"
    Write-Host "3) Subir especifico: backend"
    Write-Host "4) Subir especifico: frontend"
    Write-Host "5) Sair"
    Write-Host ""

    $option = Read-Host "Escolha uma opcao [1-5]"
    switch ($option) {
        "1" { Deploy-All }
        "2" { Deploy-Database }
        "3" { Deploy-Backend }
        "4" { Deploy-Frontend }
        "5" { return }
        default { throw "Opcao invalida: $option" }
    }
}

Test-Kubectl

switch ($Component) {
    "" { Show-Menu }
    "all" { Deploy-All }
    "todos" { Deploy-All }
    "banco" { Deploy-Database }
    "db" { Deploy-Database }
    "back" { Deploy-Backend }
    "backend" { Deploy-Backend }
    "front" { Deploy-Frontend }
    "frontend" { Deploy-Frontend }
}
