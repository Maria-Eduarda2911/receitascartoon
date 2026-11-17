# Receitas Toon

Catálogo de receitas de pratos que aparecem em desenhos animados. Cada receita
mostra a **cena do episódio** em que o prato aparece, com ingredientes e modo de
preparo.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Podman](https://img.shields.io/badge/Podman-Container-892CA0?logo=podman&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-minikube-326CE5?logo=kubernetes&logoColor=white)

Projeto da disciplina **Tópicos Especiais em Sistemas Operacionais (Linux e Docker)**.

## O que tem no catálogo

| Receita | Desenho | Onde aparece |
|---|---|---|
| Hambúrguer de Siri | Bob Esponja | T1E1 "Help Wanted" |
| Cachorro-quente Krusty | Os Simpsons | T28 "Fatzcarraldo" |
| Donut Rosa do Homer | Os Simpsons | T7E6 "Treehouse of Horror VI" |
| Ramen Ichiraku Caseiro | Naruto | Ep. 1 "Enter: Naruto Uzumaki!" |
| Panqueca de Bacon do Finn e Jake | Hora de Aventura | T4E16 "Burning Low" |

## Funcionalidades

- Listar receitas, buscar por nome e filtrar por desenho
- Página da receita com a cena do episódio, ingredientes (com opção de marcar o que já separou) e passo a passo
- Curtir receitas e cadastrar novas
- API JSON em `/api/receitas`
- Rodapé dinâmico mostrando o container ou pod que atendeu à requisição (útil para ver o balanceamento no Kubernetes)

## Como rodar o projeto

### 1. Via Container com Podman / Docker (Recomendado)

A forma mais rápida e segura de rodar o projeto é utilizando o script automatizado `run_container.sh`. Ele isola a aplicação do Python do sistema operacional, evitando conflitos de dependências e garantindo um ambiente padronizado com SQLite.

**Passo a passo:**

1. Clone o repositório e entre na pasta do projeto:
   ```bash
   git clone <url-do-repositorio>
   cd receitascartoon
   ```

2. Dê permissão de execução ao script de automação (necessário apenas na primeira vez):
   ```bash
   chmod +x run_container.sh
   ```

3. Execute o script para construir e iniciar a aplicação:
   ```bash
   ./run_container.sh
   ```
   > **O que esse script faz automaticamente?**
   > - Verifica e remove instâncias antigas do container (`receitascartoon_web_1`) para evitar conflito de portas.
   > - Constrói a imagem a partir de `app/Dockerfile`, executando a suíte de testes automatizados (`pytest`) durante o *build*.
   > - Sobe o servidor web Gunicorn em segundo plano mapeado na porta **8080** com banco SQLite ativado (`USE_SQLITE=1`).

4. Abra o navegador e acesse:
   ```text
   http://localhost:8080
   ```

**Comandos úteis de gerenciamento do container:**
- **Ver logs em tempo real:** `podman logs -f receitascartoon_web_1`
- **Parar a aplicação:** `podman stop receitascartoon_web_1`

---

### 2. Kubernetes (Minikube)

Para testar a infraestrutura completa com banco de dados PostgreSQL, persistência e balanceamento de carga entre múltiplos pods:

1. Inicie o cluster do Minikube:
   ```bash
   minikube start --driver=docker
   ```

2. Aponte o terminal para o ambiente de containers do Minikube e construa a imagem a partir da raiz do projeto:
   ```bash
   eval $(minikube docker-env)
   docker build -f app/Dockerfile -t receitas-toon:1.0 .
   ```

3. Aplique os manifestos do banco de dados e da aplicação web:
   ```bash
   kubectl apply -f k8s/postgres.yaml
   kubectl apply -f k8s/app.yaml
   ```

4. Acompanhe a inicialização dos pods até ficarem com status `Running`:
   ```bash
   kubectl get pods -w
   ```

5. Obtenha a URL de acesso ao serviço:
   ```bash
   minikube service receitas-web --url
   ```

## Imagens das cenas

O site não traz imagens prontas: cada receita usa um **print do episódio** que
você salva em `app/static/images/cenas/`. O nome do arquivo é o título da
receita sem acentos, em minúsculas e com hífens:

| Receita | Arquivo | O que capturar |
|---|---|---|
| Hambúrguer de Siri | `hamburguer-de-siri.jpg` | Bob Esponja na chapa do Siri Cascudo (T1E1 "Help Wanted"). |
| Cachorro-quente Krusty | `cachorro-quente-krusty.jpg` | Homer comendo chili dogs na carrocinha do Deuce (T28 "Fatzcarraldo"). |
| Donut Rosa do Homer | `donut-rosa-do-homer.jpg` | Homer com a rosquinha da Lard Lad (T7E6 "Treehouse of Horror VI"). |
| Ramen Ichiraku Caseiro | `ramen-ichiraku-caseiro.jpg` | Naruto e Iruka no Ichiraku (episódio 1). |
| Panqueca de Bacon do Finn e Jake | `panqueca-de-bacon-do-finn-e-jake.jpg` | Jake fazendo as panquecas (T4E16 "Burning Low"). |

- Formatos aceitos: `.jpg`, `.jpeg`, `.png` ou `.webp`. Proporção ideal 16:10 (ex.: 1280x800).
- O site procura o arquivo a cada acesso (sem necessidade de reiniciar o container).
- Sem arquivo de imagem, o card exibe um fundo colorido com o emoji do desenho correspondente.
- Receitas cadastradas pelo próprio site seguem automaticamente a mesma regra (ex.: `pizza-do-chaves.jpg`).
- Informações dos episódios e créditos ficam centralizados em `app/seed_data.py`.

## Arquitetura

```text
Navegador -> Service (NodePort) -> Pods receitas-web (Flask + SQLite/Postgres) -> Volume Persistente
```

Sem PostgreSQL configurado (ou com a variável `USE_SQLITE=1`), a aplicação utiliza SQLite de forma transparente.

## Estrutura do Repositório

```text
app/
  app.py                 Rotas Flask e lógica principal de acesso ao banco
  Dockerfile             Configuração de build da imagem e execução de testes
  seed_data.py           Dados estáticos de desenhos, receitas e cenas
  templates/             Páginas HTML estilizadas com Jinja2
  static/css/            Folhas de estilo
  static/images/cenas/   Prints dos episódios dos desenhos
k8s/                     Manifestos de deploy para Kubernetes
requirements.txt         Dependências Python do projeto
run_container.sh         Script de automação para build e execução via Podman/Docker
tests/                   Testes automatizados com pytest
```

## Recursos do Kubernetes Utilizados

- **Deployment:** Réplicas redundantes do front-end web e banco de dados.
- **Service:** Balanceamento de carga entre os pods.
- **ConfigMap & Secret:** Gestão isolada de configurações e credenciais de banco de dados.
- **PersistentVolumeClaim (PVC):** Persistência dos dados do banco.
- **Probes de saúde:** Verificações de *readiness* e *liveness* em `/health`.
- **Resource Limits:** Limites de CPU e memória por container.

## Testes Automatizados

Os testes são executados automaticamente durante o build da imagem Docker/Podman (`app/Dockerfile`). Caso queira rodá-los manualmente no ambiente local:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest flask
python -m pytest tests
```

## Demonstração no Kubernetes

```bash
# 1. Balanceamento: recarregue a página e veja o nome do pod mudar no rodapé

# 2. Auto-recuperação: apague um pod do site e veja o Kubernetes recriar
kubectl get pods
kubectl delete pod <nome-de-um-pod-receitas-web>
kubectl get pods -w

# 3. Escalar réplicas
kubectl scale deployment receitas-web --replicas=5

# 4. Persistência: apague o pod do banco e veja que as receitas continuam
kubectl delete pod -l app=postgres
kubectl get pods -w

# 5. Atualização gradual (Rolling Update)
kubectl rollout restart deployment/receitas-web
```

## Créditos

Projeto acadêmico, sem fins comerciais. Os desenhos, personagens e imagens
pertencem aos seus respectivos detentores de direitos autorais:

- Bob Esponja (Nickelodeon/Paramount)
- Os Simpsons (20th Television/Disney)
- Naruto (Masashi Kishimoto / Shueisha, TV Tokyo, Pierrot)
- Hora de Aventura (Cartoon Network / Warner Bros. Discovery)