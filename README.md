# Receitas Toon

Catálogo de receitas de pratos que aparecem em desenhos animados. Cada receita
mostra a **cena do episódio** em que o prato aparece, com ingredientes e modo de
preparo.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-minikube-326CE5?logo=kubernetes&logoColor=white)

Projeto da disciplina **Tópicos Especiais em Sistemas Operacionais (Linux e Docker)**.

## O que tem no catálogo

| Receita | Desenho | Onde aparece |
|---|---|---|
| Hambúrguer de Siri | Bob Esponja | T1E1 "Help Wanted" |
| Cachorro-quente Krusty | Os Simpsons | T28 "Fatzcarraldo" |
| Donut Rosa do Homer | Os Simpsons | T7E6 "Treehouse of Horror VI" |
| Ramen Ichiraku Caseiro | Naruto | Ep. 1 "Enter: Naruto Uzumaki!" |
| Panqueca de Bacon do Finn e Jake | Hora de Aventura | T4E16 "Burning Low"

## Funcionalidades

- Listar receitas, buscar por nome e filtrar por desenho
- Página da receita com a cena do episódio, ingredientes (com opção de marcar o que já separou) e passo a passo
- Curtir, editar, remover e cadastrar receitas
- API JSON em `/api/receitas`
- Rodapé dinâmico mostrando o pod que atendeu à requisição (útil para observar o balanceamento de carga)[cite: 2, 16, 19, 20, 21, 22]

## Como rodar o projeto (Kubernetes)

A execução oficial do projeto ocorre exclusivamente no cluster Kubernetes com banco **PostgreSQL**, persistência via **PVC**, credenciais via **Secret**, configurações via **ConfigMap**, balanceamento via **Service**, **Ingress** e escalonamento automático via **HPA**.

### Passo a passo

1. Clone o repositório e entre na pasta do projeto:
   ```bash
   git clone <url-do-repositorio>
   cd receitascartoon
Inicie o cluster do Minikube:Bashminikube start --driver=docker
Aponte o terminal para o daemon de containers do Minikube e construa a imagem a partir da raiz do projeto:Basheval $(minikube docker-env)
docker build -f app/Dockerfile -t receitas-toon:1.0 .
Aplique os manifestos do Kubernetes na ordem das dependências:Bashkubectl apply -f k8s/postgres-pvc.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/app.yaml
kubectl apply -f k8s/hpa.yaml
kubectl apply -f k8s/ingress.yaml
(Ou kubectl apply -f k8s/ após confirmar que os recursos base existem.)[cite: 2, 10, 11, 12, 13]Acompanhe os pods até ficarem com status Running e READY:Bashkubectl get pods -w
Acesse a aplicação via Service (NodePort) ou Ingress:Bashminikube service receitas-web --url
Caso utilize o Ingress (receitas.local), habilite o addon ingress no Minikube (minikube addons enable ingress) e aponte receitas.local para o IP do cluster.   Imagens das cenasO site não traz imagens prontas: cada receita usa um print do episódio que
você salva em app/static/images/cenas/. O nome do arquivo é o título da
receita sem acentos, em minúsculas e com hífens[cite: 2]:ReceitaArquivoO que capturarHambúrguer de Sirihamburguer-de-siri.jpgBob Esponja na chapa do Siri Cascudo (T1E1 "Help Wanted").Cachorro-quente Krustycachorro-quente-krusty.jpgHomer comendo chili dogs na carrocinha do Deuce (T28 "Fatzcarraldo").Donut Rosa do Homerdonut-rosa-do-homer.jpgHomer com a rosquinha da Lard Lad (T7E6 "Treehouse of Horror VI").Ramen Ichiraku Caseiroramen-ichiraku-caseiro.jpgNaruto e Iruka no Ichiraku (episódio 1).Panqueca de Bacon do Finn e Jakepanqueca-de-bacon-do-finn-e-jake.jpgJake fazendo as panquecas (T4E16 "Burning Low").[cite: 2]Formatos aceitos: .jpg, .jpeg, .png ou .webp. Proporção ideal 16:10 (ex.: 1280x800).O site procura o arquivo a cada acesso (sem necessidade de reiniciar os pods).Sem arquivo de imagem, o card exibe um fundo colorido com o emoji do desenho correspondente.Receitas cadastradas pelo próprio site seguem automaticamente a mesma regra.Informações dos episódios e créditos ficam centralizados em app/seed_data.py.   ArquiteturaPlaintextCliente (Service NodePort / Ingress) -> Pods receitas-web (Flask + Gunicorn) -> Service postgres -> Pod postgres + PVC
```[cite: 2, 10, 11, 12, 13, 16]

## Estrutura do Repositório

```text
app/
  app.py                 Rotas Flask, conexão PostgreSQL e healthcheck
  Dockerfile             Build da imagem da aplicação com usuário não-root (UID 1001)
  seed_data.py           Dados iniciais de desenhos, receitas e cenas
  templates/             Páginas HTML estilizadas com Jinja2
  static/                Folhas de estilo, ativos e prints das cenas
k8s/
  app.yaml               ConfigMap, Deployment (receitas-web) e Service
  hpa.yaml               HorizontalPodAutoscaler para receitas-web
  ingress.yaml           Regra de Ingress para receitas.local
  postgres-pvc.yaml      PersistentVolumeClaim para dados do PostgreSQL
  postgres.yaml          Deployment e Service do PostgreSQL
  secret.yaml            Secret com credenciais de acesso ao banco
requirements.txt         Dependências Python do projeto
tests/                   Testes automatizados com pytest
```[cite: 2, 10, 11, 12, 13, 14, 15, 16, 17]

## Recursos do Kubernetes Utilizados

- **Deployment:** Réplicas redundantes do front-end web (`receitas-web`) e instância do banco (`postgres`)[cite: 2, 10, 11].
- **Service:** Balanceamento de carga entre os pods da aplicação e descoberta interna do banco[cite: 2, 10, 11].
- **ConfigMap & Secret:** Gestão isolada de parâmetros (`DB_HOST`, `DB_NAME`) e credenciais (`DB_USER`, `DB_PASSWORD`)[cite: 2, 10].
- **PersistentVolumeClaim (PVC):** Persistência dos dados do PostgreSQL[cite: 2, 11, 12].
- **HorizontalPodAutoscaler (HPA):** Escalonamento automático das réplicas da aplicação conforme uso de CPU[cite: 2, 13].
- **Probes de saúde:** Verificações de *readiness* e *liveness* em `/health`[cite: 2, 10, 16].
- **SecurityContext & Resource Limits:** Execução como usuário não-root (`1001`), drop de capabilities e limites de CPU/memória[cite: 2, 10, 14].

## Testes Automatizados

Para rodar os testes automatizados localmente (utilizando `USE_SQLITE=1` para isolar o teste da instância do cluster):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
USE_SQLITE=1 python -m pytest tests
```[cite: 2, 9]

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
```[cite: 2, 10, 11, 13]

## Créditos

Projeto acadêmico, sem fins comerciais. Os desenhos, personagens e imagens
pertencem aos seus respectivos detentores de direitos autorais:

- Bob Esponja (Nickelodeon/Paramount)
- Os Simpsons (20th Television/Disney)
- Naruto (Masashi Kishimoto / Shueisha, TV Tokyo, Pierrot)
- Hora de Aventura (Cartoon Network / Warner Bros. Discovery)[cite: 2]
