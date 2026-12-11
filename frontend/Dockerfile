FROM nginx:1.27-alpine

# A imagem do nginx aplica envsubst nos arquivos de /etc/nginx/templates
COPY frontend/default.conf.template /etc/nginx/templates/default.conf.template
COPY app/static/ /usr/share/nginx/html/static/

ENV BACKEND_URL=http://receitas-backend:5000

EXPOSE 80