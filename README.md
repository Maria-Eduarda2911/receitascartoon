# Receitas Toon em Kubernetes (k3s, 3 servers, alta disponibilidade)

Projeto da disciplina **Tópicos Especiais em Sistemas Operacionais** — IFPE Campus Paulista.

Catálogo de receitas de pratos de desenhos animados (Flask + PostgreSQL), implantado em um cluster **k3s com 3 nós** (cada um é control plane, etcd e worker) que **continua no ar quando uma máquina cai**.

## Arquitetura

```text
                      vIP da aplicação (kube-vip, ARP)  ->  http://<APP_VIP>/
                                      |
          +---------------------------+---------------------------+
          |                           |                           |
       nó 1                         nó 2                        nó 3
   frontend (nginx)            frontend (nginx)            frontend (nginx)
   backend  (Flask)            backend  (Flask)            backend  (Flask)
   postgres (instância)        postgres (instância)        postgres (instância)
   k3s server + etcd           k3s server + etcd           k3s server + etcd
          \_______ Service receitas-backend / receitas-db-rw (sempre o primário) _______/
```

| Componente | O que é | Réplicas |
|---|---|---|
| **frontend** | nginx: serve `/static` e faz proxy do resto para o backend | 3 (1 por nó) |
| **backend** | Flask + Gunicorn (rotas, API JSON, regras) | 3 (1 por nó) |
| **banco** | PostgreSQL 16 gerenciado pelo operador CloudNativePG: 1 primário + 2 réplicas | 3 (1 por nó) |
| **vIP** | kube-vip anuncia o IP por ARP a partir de um dos nós | — |

## Como cada requisito foi atendido

### Cluster (15%)
- 3 máquinas com `k3s server`; o primeiro com `cluster-init: true` (etcd embarcado), os outros com `server:` apontando para o cluster. Com 3 membros no etcd, o quórum (2 de 3) sobrevive à perda de qualquer nó. Arquivos: `k3s/config-node1.yaml`, `k3s/config-node2-3.yaml`.
- Dois IPs livres na rede (fora do DHCP): **`API_VIP`** (API do Kubernetes, 6443, para o `kubectl` continuar funcionando com um nó fora) e **`APP_VIP`** (a aplicação).
- Detecção rápida de nó morto (valores padrão são 40 s / 300 s): `node-monitor-grace-period=20s`, `node-status-update-frequency=5s` e tolerâncias de `30s` no apiserver. Assim os pods do nó caído saem dos Services em ~20 s e o que precisa ser recriado (CoreDNS, operador) é recriado em ~50 s.

### Um único endereço (vIP)
- `manifests/30-frontend.yaml`: Service `type: LoadBalancer` com a anotação `kube-vip.io/loadbalancerIPs: <APP_VIP>`.
- `k3s/kube-vip.yaml`: DaemonSet do kube-vip nos 3 nós. Um nó vence a eleição (Lease), responde ao ARP do vIP e leva o tráfego até os pods pelo kube-proxy. Se ele cair, outro nó assume em poucos segundos. O `servicelb` e o Traefik do k3s ficam desligados.
- Funciona com as VMs em **modo bridge** (ARP precisa estar na mesma rede L2).

### Réplicas, uma por nó, garantidas na configuração (20%)
Em `frontend` e `backend` (`manifests/20-backend.yaml`, `30-frontend.yaml`):
- `replicas: 3`;
- `podAntiAffinity` **obrigatória** (`requiredDuringScheduling…`) por `kubernetes.io/hostname` — o scheduler nunca coloca 2 pods iguais no mesmo nó;
- `topologySpreadConstraints` com `maxSkew: 1` e `DoNotSchedule`;
- `strategy.rollingUpdate.maxSurge: 0` (com 3 nós ocupados não existe espaço para um 4º pod durante a atualização).

No banco (`manifests/10-postgres-cluster.yaml`): `instances: 3` e `enablePodAntiAffinity` com `podAntiAffinityType: required`.

### Banco replicado (25%)
- **CloudNativePG**: 1 primário + 2 réplicas com *streaming replication*; cada instância tem o seu volume (`local-path`) no próprio nó.
- **Replicação síncrona por quórum** (`synchronous: {method: any, number: 1, dataDurability: required}`): uma gravação só é confirmada ao usuário depois de gravada em pelo menos uma réplica. Logo, **nada confirmado antes da falha se perde**: a réplica promovida a primária tem o dado.
- Com 1 nó desligado sobra 1 réplica para confirmar commits, então **as gravações continuam**.
- O backend sempre usa `receitas-db-rw`, Service que o operador repõe no novo primário após o failover. As credenciais vêm do Secret `receitas-db-app`, gerado pelo operador (nada de senha no repositório).
- O operador também roda com 2 réplicas em nós diferentes (`k3s/cnpg-values.yaml`), porque é ele quem promove a réplica.

### Sobrevivência à queda de um nó (25%)
Sequência esperada ao desligar um nó: ~20 s depois ele fica `NotReady`; os pods dele saem dos Services (frontend/backend continuam nos outros 2 nós); se o nó segurava o vIP, o kube-vip move o vIP; se segurava o primário do banco, o operador promove uma réplica e o `receitas-db-rw` passa a apontar para ela. O nginx tenta outro pod do backend quando um não responde (`proxy_next_upstream`), e o backend usa `/healthz` (sem consultar o banco) nas probes, para um failover do banco não reiniciar os pods.

## Passo a passo

### 0. Pré-requisitos
- 3 máquinas Linux (Ubuntu/Debian), mesma rede, IPs fixos, **em máquinas físicas diferentes**, com acesso à internet **na primeira instalação**.
- Dois IPs livres na mesma sub-rede: `API_VIP` e `APP_VIP`. Descubra o nome da interface com `ip -br a` (precisa ser o mesmo nome nos 3 nós; se forem diferentes, ajuste `vip_interface` em `k3s/kube-vip.yaml`).
- Uma conta em um registry público (GHCR ou Docker Hub) para as 2 imagens — ou use o modo offline do item 3.
- `docker` (ou `podman`) e `helm` na máquina de onde você administra.

### 1. Preencher os parâmetros
```bash
git clone <url-do-repositorio> && cd receitascartoon
scripts/configure.sh eth0 192.168.0.240 192.168.0.241 ghcr.io/SEU_USUARIO
```

Sem argumentos, o script reutiliza a configuração já salva. Na primeira execução, ele pergunta uma vez pelos parâmetros e gera o token automaticamente:

```bash
scripts/configure.sh
```

### 2. Montar o cluster k3s
**Nó 1**
```bash
scripts/install-node1.sh
sudo k3s kubectl get nodes
ping -c2 192.168.0.240
```
**Nós 2 e 3** (depois que o `API_VIP` responder; ou troque o `server:` pelo IP do nó 1)
```bash
scripts/install-node2-3.sh
```
**Máquina de administração** (usa o vIP da API, então funciona com um nó fora)
```bash
export K3S_NODE=IP_DO_NO1
export K3S_NODE_USER=usuario
scripts/configure.sh eth0 192.168.0.240 192.168.0.241 ghcr.io/SEU_USUARIO
kubectl get nodes -o wide           # 3 nós Ready, roles control-plane,etcd,master
```
**CoreDNS em 3 réplicas** (o k3s sobe só 1; se o nó dele cair, nenhum pod resolve nomes):
```bash
kubectl -n kube-system scale deploy coredns --replicas=3
```

### 3. Construir e publicar as imagens
```bash
docker build -f app/Dockerfile      -t ghcr.io/SEU_USUARIO/receitas-backend:1.2  .
docker build -f frontend/Dockerfile -t ghcr.io/SEU_USUARIO/receitas-frontend:1.2 .
docker push ghcr.io/SEU_USUARIO/receitas-backend:1.2
docker push ghcr.io/SEU_USUARIO/receitas-frontend:1.2   # deixe os pacotes públicos
```
*Modo offline (sem registry)*: `docker save <imagem> | ssh no1 'sudo k3s ctr images import -'` para cada imagem e cada nó.

### 4. Operador do PostgreSQL e banco
```bash
helm repo add cnpg https://cloudnative-pg.github.io/charts
helm upgrade --install cnpg cnpg/cloudnative-pg -n cnpg-system --create-namespace -f k3s/cnpg-values.yaml
kubectl -n cnpg-system rollout status deploy/cnpg-cloudnative-pg

kubectl apply -f manifests/00-namespace.yaml
kubectl apply -f manifests/10-postgres-cluster.yaml
kubectl -n receitas wait --for=condition=Ready cluster/receitas-db --timeout=600s
```

### 5. Aplicação
```bash
kubectl apply -f manifests/20-backend.yaml
kubectl apply -f manifests/30-frontend.yaml
kubectl -n receitas get pods -o wide     # 3 frontend + 3 backend + 3 postgres, um de cada por nó
kubectl -n receitas get svc receitas-frontend   # EXTERNAL-IP = APP_VIP
curl -i http://192.168.0.241/
```

Para implantar automaticamente, use o script abaixo. Ele verifica o acesso ao cluster e aceita implantação completa ou de um componente por vez:

```bash
scripts/deploy.sh
```

O menu oferece quatro opções:

1. Banco, backend e frontend;
2. Apenas banco;
3. Apenas backend;
4. Apenas frontend.

Também é possível executar diretamente, sem o menu:

```bash
scripts/deploy.sh all
scripts/deploy.sh banco
scripts/deploy.sh back
scripts/deploy.sh front
```

No Windows, use a versão nativa em PowerShell. Abra o PowerShell na pasta do projeto e execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\deploy.ps1
```

Também é possível informar o componente diretamente:

```powershell
.\scripts\deploy.ps1 all
.\scripts\deploy.ps1 banco
.\scripts\deploy.ps1 back
.\scripts\deploy.ps1 front
```

### 6. Dica para o dia da apresentação
Faça **todos** os `pull` antes (imagens do postgres, do operador, do kube-vip e as suas ficam em cache em cada nó) e leve roteador próprio ou use o hotspot do celular em 5 GHz. As máquinas precisam manter os mesmos IPs (fixos).

## Roteiro do teste de falha

```bash
kubectl get nodes                          # 1. 3 nós Ready
kubectl -n receitas get pods -o wide       #    pods distribuídos
scripts/db-status.sh                       #    papel e nº de receitas em cada instância
# 2. cadastre uma receita em http://<APP_VIP>/nova
scripts/monitor.sh 192.168.0.241           # 3. em outro terminal, deixe rodando
# 4. o professor desliga uma máquina
kubectl get nodes                          # 5. um NotReady; o monitor volta a 200
scripts/db-status.sh                       # 6. a receita do passo 2 continua lá; cadastre outra
# 7. bônus: religue a máquina
kubectl -n receitas get pods -o wide -w    #    o cluster se recompõe sozinho
```
Aprovado quando: a instabilidade dura ≤ 60 s, nenhum dado se perde e há gravação com o nó desligado.

## Limitações conhecidas (leia antes de apresentar)
- **Upload de imagem no formulário**: o arquivo fica no disco do pod do backend que recebeu o POST; os outros pods não o têm (a imagem só aparece quando a requisição cai nesse pod). As imagens do catálogo, que vão dentro da imagem Docker, não são afetadas. Para o teste de falha, cadastre receitas **sem** upload (ou guarde a imagem no banco/volume compartilhado).
- Durante o failover do banco (tipicamente algumas dezenas de segundos), páginas que consultam o banco devolvem erro 500, não 200; o objetivo é que isso volte a 200 em até 60 s.
- `local-path` prende cada volume ao seu nó: uma instância do PostgreSQL só volta quando o nó dela volta (as outras 2 seguem atendendo).
- Os manifestos foram escritos para estas versões: k3s atual (canal stable), kube-vip v0.8.9, CloudNativePG com `spec.postgresql.synchronous` (≥ 1.25), PostgreSQL 16.

## Diagnóstico rápido
```bash
kubectl -n kube-system get ds kube-vip-ds ; kubectl -n kube-system logs ds/kube-vip-ds | tail
kubectl get lease -n kube-system | grep plndr      # quem segura cada vIP
kubectl -n receitas describe cluster receitas-db   # estado do failover do banco
kubectl -n receitas logs deploy/receitas-backend | tail
ip -br a | grep <VIP>                              # em qual nó o vIP está agora
```

## Aplicação (resumo)
Catálogo de 12 receitas de desenhos (Tiana, Siri, Garfield, Naruto, Simpsons, Pica-Pau, Pucca, Ratatouille, Scooby-Doo, Steven Universo…), com busca, filtro por desenho, curtidas, cadastro/edição/remoção, API em `/api/receitas`. O rodapé mostra o pod do backend que atendeu — útil para ver o balanceamento. Rodar localmente com SQLite: `USE_SQLITE=1 python -m pytest tests`.

## Teste local rápido

Para executar toda a aplicação no Kubernetes local:

```bash
./scripts/run-kubernetes.sh
```

O script usa Minikube, adapta o projeto para um único nó e expõe o frontend por NodePort.

Para testar na máquina atual, sem VIP, k3s, Kubernetes ou três servidores:

```bash
./scripts/run-local.sh
```

Depois abra http://127.0.0.1:8080/

Para acompanhar ou encerrar:

```bash
docker compose -f docker-compose.local.yml logs -f
docker compose -f docker-compose.local.yml down
```

## Estrutura
```text
app/            backend Flask (+ Dockerfile, templates, static)
frontend/       nginx (Dockerfile + nginx.conf)
k3s/            config dos servers, kube-vip e valores do operador
manifests/      namespace, cluster PostgreSQL, backend, frontend (+ vIP)
scripts/        configure.sh, monitor.sh, db-status.sh
tests/          testes automatizados
```

Projeto acadêmico, sem fins comerciais. Desenhos, personagens e imagens pertencem aos seus respectivos detentores de direitos autorais.
