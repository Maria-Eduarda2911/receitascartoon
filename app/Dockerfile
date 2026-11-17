FROM python:3.12-slim

# Utilizador sem privilégios (boa prática de segurança)
RUN useradd -r -u 1001 appuser

WORKDIR /app

# Copia e instala as dependências a partir da raiz do contexto
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir pytest

# Copia o código da aplicação de app/ e os testes da raiz
COPY app/app.py app/seed_data.py ./
COPY app/templates/ templates/
COPY app/static/ static/
COPY tests/ tests/

# Executa os testes automatizados durante o build da imagem
RUN export USE_SQLITE=1 && python -m pytest tests/

USER 1001
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "app:app"]
