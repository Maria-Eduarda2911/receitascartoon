# Receitas Toon

Catálogo de receitas de pratos que aparecem em desenhos animados e filmes de animação. Cada receita mostra a **cena do episódio**, os créditos de origem, os ingredientes e o modo de preparo.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-minikube-326CE5?logo=kubernetes&logoColor=white)

Projeto da disciplina **Tópicos Especiais em Sistemas Operacionais (Linux e Docker)**.

## O que tem no catálogo

| Receita | Desenho | Onde aparece |
|---|---|---|
| Bolinhos da Tiana | A Princesa e o Sapo | Filme "A Princesa e o Sapo" (2009) |
| Hambúrguer de Siri | Bob Esponja | T1E1 "Help Wanted" |
| Lasanha do Garfield | Garfield | T1E1 "Peace & Quiet" |
| Panqueca de Bacon | Hora de Aventura | T4E16 "Burning Low" |
| Ramen Ichiraku Caseiro | Naruto | Ep. 1 "Enter: Naruto Uzumaki!" |
| Donut Rosa do Homer | Os Simpsons | T7E6 "Treehouse of Horror VI" |
| Hambúrguer do Krusty | Os Simpsons | T17E3 "Milhouse of Sand and Fog" |
| Torta Escocesa do Pica-Pau | Pica-Pau | T1E7 "The Screwdriver" (O Biruta Escocês) |
| Macarrão Jajangmyeon da Pucca | Pucca | T1E1 "Funny Love Eruption" |
| Ratatouille do Remy | Ratatouille | Filme "Ratatouille" (2007) |
| Sanduíche do Scooby-Doo | Scooby-Doo | T1E1 "What a Night for a Knight" |
| Biscoitos Gatinho | Steven Universo | T1E1 "Gem Glow" |

## Funcionalidades

- Listar as 12 receitas oficiais, buscar por nome e filtrar pelas 11 categorias de desenhos
- Página da receita com a cena do episódio, legenda personalizada, créditos do estúdio, ingredientes (com opção de marcar o que já separou) e passo a passo
- Curtir, editar, remover e cadastrar novas receitas (com criação dinâmica de categorias e upload de imagens)
- API JSON em `/api/receitas` e criação de categorias via `POST /api/desenhos`
- Endpoint de verificação de saúde em `/health`
- Rodapé dinâmico mostrando o pod que atendeu à requisição (útil para observar o balanceamento de carga)

## Como rodar o projeto (Kubernetes)

A execução do projeto ocorre no cluster Kubernetes com banco **PostgreSQL**, persistência via **PVC**, credenciais via **Secret**, configurações via **ConfigMap**, balanceamento via **Service**, **Ingress** e escalonamento automático via **HPA**.

A inicialização do banco (`garantir_banco_em_background`) roda de forma assíncrona em background para não bloquear a subida dos workers do Gunicorn, e o deployment conta com `requests.cpu: "200m"` e *probes* em `/health` para estabilidade em ambientes com Docker ou Podman.

### Passo a passo

1. Clone o repositório e entre na pasta do projeto:
   ```bash
   git clone <url-do-repositorio>
   cd receitascartoon
   ```

2. Para fazer o deploy automaticamente, com Docker (ou Podman), Minikube e `kubectl` instalados:
   ```bash
   ./run_container.sh
   ```
   O script detecta o engine de container, inicia o cluster Minikube quando necessário, constrói e carrega a imagem `localhost/receitas-toon:1.1`, aplica os manifestos e mantém o `port-forward` ativo em `http://localhost:8080`.

   Como alternativa, siga os passos manuais abaixo.

3. Inicie o cluster do Minikube:
   ```bash
   minikube start --driver=docker
   # ou, caso utilize Podman:
   # minikube start --driver=podman
   ```

4. Construa a imagem `localhost/receitas-toon:1.1` a partir da raiz do projeto e carregue no Minikube:
   ```bash
   docker build -f app/Dockerfile -t localhost/receitas-toon:1.1 .
   minikube image load localhost/receitas-toon:1.1
   ```
   *(Caso utilize Podman: `podman build -f app/Dockerfile -t localhost/receitas-toon:1.1 .`, exporte com `podman save -o receitas-toon.tar localhost/receitas-toon:1.1` e carregue com `minikube image load receitas-toon.tar`.)*

5. Aplique os manifestos do Kubernetes na ordem das dependências:
   ```bash
   kubectl apply -f k8s/postgres-pvc.yaml
   kubectl apply -f k8s/secret.yaml
   kubectl apply -f k8s/postgres.yaml
   kubectl apply -f k8s/app.yaml
   kubectl apply -f k8s/hpa.yaml
   kubectl apply -f k8s/ingress.yaml
   ```

6. Acompanhe os pods até ficarem com status `Running` e `1/1` em `READY`:
   ```bash
   kubectl get pods -w
   ```

7. Acesse a aplicação localmente via `port-forward` (ou pelo *Service* / *Ingress*):
   ```bash
   kubectl port-forward svc/receitas-web 8080:80
   ```
   Abra `http://127.0.0.1:8080` no navegador. Caso utilize o Ingress (`receitas.local`), habilite o addon `ingress` no Minikube (`minikube addons enable ingress`) e aponte `receitas.local` para o IP do cluster.

### Imagens das cenas

As imagens oficiais do catálogo ficam versionadas em `app/static/images/cenas/`. O sistema resolve automaticamente cada arquivo pelo *slug* do título da receita (em minúsculas, sem acentos e separado por hífens):

| Receita | Arquivo | Cena retratada |
|---|---|---|
| Bolinhos da Tiana | `bolinhos-da-tiana.jpg` | Tiana prepara os beignets com açúcar de confeiteiro e mel |
| Hambúrguer de Siri | `hamburguer-de-siri.jpg` | Bob Esponja prepara os primeiros Hambúrgueres de Siri no Siri Cascudo |
| Lasanha do Garfield | `lasanha-do-garfield.jpg` | Garfield devora uma travessa inteira de lasanha recém-saída do forno |
| Panqueca de Bacon | `panqueca-de-bacon.png` | Jake prepara panquecas de bacon na frigideira |
| Ramen Ichiraku Caseiro | `ramen-ichiraku-caseiro.png` | Iruka leva Naruto para comer ramen no Ichiraku |
| Donut Rosa do Homer | `donut-rosa-do-homer.jpg` | Homer com a rosquinha colossal da Lard Lad Donuts |
| Hambúrguer do Krusty | `hamburguer-do-krusty.jpg` | Krusty apresenta o gigantesco hambúrguer do Krusty Burger |
| Torta Escocesa do Pica-Pau | `torta-escocesa-do-pica-pau.jpg` | Pica-Pau é hipnotizado pelo aroma da torta escocesa |
| Macarrão Jajangmyeon da Pucca | `macarrao-jajangmyeon-da-pucca.jpg` | Chefs do restaurante Goh-Rong preparam tigelas de jajangmyeon |
| Ratatouille do Remy | `ratatouille-do-remy.jpg` | Remy serve o ratatouille ao crítico Anton Ego no Gusteau's |
| Sanduíche do Scooby-Doo | `sanduiche-do-scooby-doo.jpg` | Scooby-Doo e Salsicha montam um sanduíche gigante de vários andares |
| Biscoitos Gatinho | `biscoitos-gatinho.jpg` | Steven comemora ao encontrar os últimos sanduíches de sorvete Cookie Cat |

- Formatos aceitos: `.jpg`, `.jpeg`, `.png` ou `.webp`. Proporção ideal 16:10 (ex.: `1280x800`).
- Uploads feitos pelo formulário web são salvos em `app/static/images/manual/`.
- Sem arquivo de imagem correspondente, o card exibe um fundo colorido com o ícone do desenho.
- Informações dos episódios e créditos ficam centralizados no dicionário `CENAS` em `app/seed_data.py`.

### Arquitetura

```text
Cliente (port-forward / Service NodePort / Ingress) -> Pods receitas-web (Flask + Gunicorn) -> Service postgres -> Pod postgres + PVC
```

## Estrutura do Repositório

```text
app/
  app.py                 Rotas Flask, conexão PostgreSQL, inicialização em background e healthcheck
  Dockerfile             Build da imagem da aplicação com usuário não-root (UID 1001)
  seed_data.py           Dados iniciais das 11 categorias, 12 receitas e dicionário CENAS
  templates/             Páginas HTML estilizadas com Jinja2
  static/                Folhas de estilo, ativos e prints das cenas (images/cenas/)
k8s/
  app.yaml               ConfigMap, Deployment (receitas-web) e Service
  hpa.yaml               HorizontalPodAutoscaler para receitas-web
  ingress.yaml           Regra de Ingress para receitas.local
  postgres-pvc.yaml      PersistentVolumeClaim para dados do PostgreSQL
  postgres.yaml          Deployment e Service do PostgreSQL
  secret.yaml            Secret com credenciais de acesso ao banco
run_container.sh         Script automatizado de build, load no Minikube, deploy e port-forward
requirements.txt         Dependências Python do projeto
tests/                   Testes automatizados com pytest
```

## Recursos do Kubernetes Utilizados

- **Deployment:** Réplicas redundantes do front-end web (`receitas-web`) e instância do banco (`postgres`)
- **Service:** Balanceamento de carga entre os pods da aplicação e descoberta interna do banco
- **ConfigMap & Secret:** Gestão isolada de parâmetros (`DB_HOST`, `DB_NAME`) e credenciais (`DB_USER`, `DB_PASSWORD`)
- **PersistentVolumeClaim (PVC):** Persistência dos dados do PostgreSQL
- **HorizontalPodAutoscaler (HPA):** Escalonamento automático das réplicas da aplicação conforme uso de CPU
- **Probes de saúde:** Verificações de *readiness* e *liveness* em `/health`
- **SecurityContext & Resource Limits:** Execução como usuário não-root (`1001`), drop de capabilities e limites de CPU/memória

## Testes Automatizados

Para rodar os testes automatizados localmente (utilizando `USE_SQLITE=1` para isolar o teste da instância do cluster):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
USE_SQLITE=1 python -m pytest tests
```

## Demonstração no Kubernetes

```bash
# 1. Balanceamento: recarregue a página e veja o nome do pod mudar no rodapé
# 2. Auto-recuperação: apague um pod do site e veja o Kubernetes recriar
kubectl get pods
kubectl delete pod <nome-de-um-pod-receitas-web>
kubectl get pods -w

# 3. Escalar réplicas manualmente ou acompanhar o HPA
kubectl scale deployment receitas-web --replicas=5
kubectl get hpa

# 4. Persistência: apague o pod do banco e veja que as receitas continuam
kubectl delete pod -l app=postgres
kubectl get pods -w

# 5. Atualização gradual (Rolling Update)
kubectl rollout restart deployment/receitas-web
```

## Créditos

Projeto acadêmico, sem fins comerciais. Os desenhos, personagens e imagens pertencem aos seus respectivos detentores de direitos autorais:

- **A Princesa e o Sapo** — Walt Disney Animation Studios (Disney)
- **Bob Esponja** — Nickelodeon (Paramount)
- **Garfield** — Paws, Inc. / Nickelodeon (Paramount)
- **Hora de Aventura** — Cartoon Network (Warner Bros. Discovery)
- **Naruto** — Masashi Kishimoto / Shueisha, TV Tokyo, Pierrot
- **Os Simpsons** — 20th Television (Disney)
- **Pica-Pau** — Walter Lantz Productions / Universal
- **Pucca** — VOOZ Character System / Jetix (Disney)
- **Ratatouille** — Disney / Pixar
- **Scooby-Doo** — Hanna-Barbera / Warner Bros. Discovery
- **Steven Universo** — Cartoon Network (Warner Bros. Discovery)
