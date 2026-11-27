FROM python:3.12-slim

# Usuário sem privilégios com UID padronizado em 1001
RUN useradd -r -u 1001 -m appuser

WORKDIR /app

# Copia e instala as dependências a partir da raiz do contexto
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação e garante posse ao usuário 1001
COPY app/app.py app/seed_data.py ./
COPY app/templates/ templates/
COPY app/static/ static/
RUN chown -R 1001:1001 /app

USER 1001
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "app:app"]